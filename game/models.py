from django.db import models
from django.contrib.auth.models import User

# =============================
# 1. 스토리 / 룸
# =============================
class Story(models.Model):
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)

    def rules_path(self, story_id=None):
        """
        story_id 기반 rules.py 경로 반환
        외부에서 id 전달 가능
        """
        sid = story_id if story_id is not None else self.id
        return f"game/rules{sid}.py"

    def __str__(self):
        return self.title
class Room(models.Model):
    story = models.ForeignKey(Story, on_delete=models.CASCADE, related_name="rooms")
    name = models.CharField(max_length=100, blank=True)
    description = models.TextField(blank=True)
     # 룰북 순서 번호

    def rulebook_path(self):
        """
        Story id 기반 AI 룰북 경로 반환
        """
        return f"ai/rulebook_room{self.story.id}.md"

    def __str__(self):
        return f"{self.story.title} - Room {self.rulebook_number}"


class PlayerState(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    story = models.ForeignKey(Story, on_delete=models.CASCADE)
    current_room = models.ForeignKey(Room, on_delete=models.SET_NULL, null=True, blank=True)

    is_game_over = models.BooleanField(default=False)
    is_escaped = models.BooleanField(default=False)
    lock_fail_count = models.IntegerField(default=0)

    def __str__(self):
        return f"{self.user.username} - {self.story.title}"


class PuzzleState(models.Model):
    player_state = models.OneToOneField(
        PlayerState,
        on_delete=models.CASCADE,
        related_name="puzzle"
    )

    wardrobe_checked = models.BooleanField(default=False)
    drawer_checked = models.BooleanField(default=False)
    locker_checked = models.BooleanField(default=False)

    paper_found = models.BooleanField(default=False)
    paper_revealed = models.BooleanField(default=False)

    wax_used = models.BooleanField(default=False)
    fake_key_created = models.BooleanField(default=False)
    has_pliers = models.BooleanField(default=False)

    lock_attempts = models.IntegerField(default=0)
    lock_disabled = models.BooleanField(default=False)

    def __str__(self):
        return f"PuzzleState({self.player_state.user.username})"
