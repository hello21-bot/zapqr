from django.contrib import admin
from django.utils.html import format_html
import json

from .models import GameResult


@admin.register(GameResult)
class GameResultAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "user",
        "game_name",
        "points_earned",
        "created_at",
    )
    list_display_links = ("id", "user")
    list_filter = ("game_name", "created_at")
    search_fields = ("user__email", "user__name", "game_name")
    ordering = ("-created_at",)
    date_hierarchy = "created_at"
    readonly_fields = ("created_at",)

    # show a compact JSON preview in the detail view
    fieldsets = (
        (None, {
            "fields": ("user", "game_name", "points_earned")
        }),
        ("Metadata", {
            "fields": ("metadata_pretty",),
            "description": "Optional metadata (level, duration, events, etc.)"
        }),
        ("Timestamps", {
            "fields": ("created_at",)
        }),
    )

    def metadata_pretty(self, obj):
        if not obj.metadata:
            return "(empty)"
        try:
            pretty = json.dumps(obj.metadata, indent=2, ensure_ascii=False)
        except Exception:
            pretty = str(obj.metadata)
        # show as <pre> so it's readable in admin detail page
        return format_html("<pre style='white-space:pre-wrap'>{}</pre>", pretty)

    metadata_pretty.short_description = "Metadata"
