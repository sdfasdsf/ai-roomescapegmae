from django.shortcuts import render, get_object_or_404
from django.http import JsonResponse
from .services import GameService, AIService
from .models import Story, Room, PlayerState



def room_view(request, story_id, room_number):
    """
    TRPG 방식 룸 진행 뷰
    - 입력: 자연어
    - 판정: 서버
    - 출력: AI 서술
    """

    story = get_object_or_404(Story, id=story_id)
    room = get_object_or_404(Room, story=story, number=room_number)

    # 플레이어 상태 (로그인 유저 기준)
    player_state, _ = PlayerState.objects.get_or_create(
        user=request.user,
        story=story,
        defaults={"current_room": room}
    )

    ai_text = None
    last_result = None

    # 플레이어 행동 처리
    if request.method == "POST":
        player_input = request.POST.get("action", "").strip()

        # 1️⃣ 행동 → 의도 추출 (AI or 단순 파서)
        intent = GameService.extract_intent(
            player_input=player_input,
            room=room,
            player_state=player_state
        )

        # 2️⃣ 서버 판정 (규칙 + 상태)
        last_result = GameService.process_intent(
            intent=intent,
            room=room,
            player_state=player_state
        )

        # 3️⃣ 상태 저장
        player_state.save()

        # 4️⃣ AI 서술 (판정 결과 기반)
        ai_text = AIService.narrate(
            room=room,
            player_state=player_state,
            intent=intent,
            result=last_result
        )

    else:
        # 첫 진입 시 방 설명
        ai_text = AIService.describe_room(room, player_state)

    return render(request, "game/room.html", {
        "room": room,
        "player_state": player_state,
        "ai_text": ai_text,
        "last_result": last_result,
    })
