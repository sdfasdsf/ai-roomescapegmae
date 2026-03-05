# game/views.py
from pathlib import Path
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages

from .models import Story, Room, PlayerState, PuzzleState
from .rules1 import process_action
from ai.narrator import narrate



@login_required
def start_view(request):
    """
    로그인 후 로비
    - 이어하기: DB에 PlayerState/PuzzleState가 있는 경우
    - 새로하기: 기존 상태 삭제 후 새로 생성
    """

    # 기존 진행 정보 확인
    try:
        player_state = PlayerState.objects.get(user=request.user)
        puzzle = player_state.puzzle
        story = player_state.story
        room = player_state.current_room
    except PlayerState.DoesNotExist:
        player_state = None
        puzzle = None
        story = None
        room = None

    if request.method == "POST":
        if "continue" in request.POST:
            if puzzle and room:
                return redirect("game:room", room_id=room.id)
            else:
                messages.warning(request, "저장된 진행 정보가 없습니다.")
        elif "new" in request.POST:
            # 1. 기존 플레이어 상태 삭제 (있으면)
            if player_state:
                if hasattr(player_state, "puzzle"):
                    player_state.puzzle.delete()
                player_state.delete()

            # 2. 기본 스토리 생성 (또는 기존 story 재사용)
            story, _ = Story.objects.get_or_create(
                id=1,
                defaults={"title": "첫 스토리", "description": "자동 생성된 스토리"}
            )

            # 3. 룸 생성 (룰북 번호는 자동 증가 가능)
            room = Room.objects.create(
                story=story,
                name="자동 생성된 방",
                description="첫 방"
            )

            # 4. PlayerState / PuzzleState 새로 생성
            player_state = PlayerState.objects.create(
                user=request.user,
                story=story,
                current_room=room
            )
            puzzle = PuzzleState.objects.create(player_state=player_state)

            return redirect("game:room", room_id=room.id)

    return render(
        request,
        "game/lobby.html",
        {
            "puzzle": puzzle,
            "story": story,
            "room": room,
        },
    )

@login_required
def room_view(request, room_id):

    player_state = get_object_or_404(PlayerState, user=request.user)
    room = get_object_or_404(Room, id=room_id)
    puzzle_state, _ = PuzzleState.objects.get_or_create(player_state=player_state)

    ai_text = None

    if request.method == "POST":
        raw_input = request.POST.get("raw_input", "").strip()
        answer_text = request.POST.get("answer_text", "").strip()

        if answer_text:
            result = process_action(
                answer_text=answer_text,
                puzzle_state=puzzle_state,
                player_state=player_state,
                room=room
            )

            if result["result"] == "clear":
                return redirect("game:clear")

            ai_text = result["message"]

        elif raw_input:
            ai_text = narrate(
                question=raw_input,
                puzzle_state=puzzle_state,
                story_rules_path=Path(f"ai/rulebook_room{room.story.id}.md")
            )

    else:
        ai_text = narrate(
            question="방을 설명해줘 단 규칙에서 플레이어가 확인 가능한것만",
            puzzle_state=puzzle_state,
            story_rules_path=Path(f"ai/rulebook_room{room.story.id}.md")
        )

    return render(
        request,
        "game/room.html",
        {
            "room": room,
            "puzzle": puzzle_state,
            "ai_text": ai_text,
        },
    )


def clear_view(request):
    """
    클리어 화면 전용
    - DB 접근 ❌
    - 상태 변경 ❌
    - 화면 출력만
    """
    return render(request, "game/clear.html")

