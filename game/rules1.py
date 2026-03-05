def process_action(answer_text, puzzle_state, player_state, room):
    if puzzle_state.lock_disabled:
        return {
            "result": "blocked",
            "message": "자물쇠는 이미 작동하지 않는다."
        }

    if answer_text == "5782":
        puzzle_state.lock_disabled = False
        puzzle_state.save()

        return {
            "result": "clear",              # ⭐ 핵심
            "message": "자물쇠가 열렸다."
        }

    puzzle_state.lock_attempts += 1

    if puzzle_state.lock_attempts >= 3:
        puzzle_state.lock_disabled = True
        puzzle_state.save()
        return {
            "result": "fail",
            "message": "자물쇠가 고장났다."
        }

    puzzle_state.save()
    return {
        "result": "wrong",
        "message": "틀린 번호다."
    }
