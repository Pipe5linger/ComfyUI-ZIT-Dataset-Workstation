"""
Node    : ZITPromptOverrideSwitchNode
Package : ComfyUI-Vespera-ZIT (v2.0 Core)
Purpose : Clean Auto-vs-Custom prompt switch for LoRA stress-testing.
          Allows seamless switching between auto-generated custom node prompts
          (ZITMatrixSequencer + ZITPromptCaptionCompiler) and a manual custom
          prompt override without rewiring the ComfyUI canvas.
"""


class ZITPromptOverrideSwitchNode:
    PROMPT_SOURCES = [
        "✨ Smart Override (Custom if Typed, else Auto)",
        "🤖 Force Auto-Generated (ZIT Matrix)",
        "✍️ Force Custom Prompt",
    ]

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "prompt_source": (
                    cls.PROMPT_SOURCES,
                    {"default": "✨ Smart Override (Custom if Typed, else Auto)"},
                ),
                "custom_prompt": (
                    "STRING",
                    {
                        "default": "",
                        "multiline": True,
                        "placeholder": "Type or paste your own custom prompt here to override auto-generated prompts...",
                    },
                ),
                "auto_prepend_trigger": ("BOOLEAN", {"default": True}),
            },
            "optional": {
                "auto_prompt": ("STRING", {"forceInput": True}),
                "trigger_word": ("STRING", {"default": "vespera", "multiline": False}),
                "extra_trigger_tags": ("STRING", {"forceInput": True}),
                "auto_append_extra_triggers": ("BOOLEAN", {"default": True}),
            },
        }

    RETURN_TYPES = ("STRING", "STRING")
    RETURN_NAMES = ("final_prompt", "active_source_telemetry")
    FUNCTION = "select_prompt"
    CATEGORY = "Vespera Dataset Suite/v2 Core"

    def select_prompt(
        self,
        prompt_source: str,
        custom_prompt: str = "",
        auto_prepend_trigger: bool = True,
        auto_prompt: str = "",
        trigger_word: str = "vespera",
        extra_trigger_tags: str = "",
        auto_append_extra_triggers: bool = True,
    ):
        custom_clean = (custom_prompt or "").strip()
        auto_clean = (auto_prompt or "").strip()
        trig = (trigger_word or "vespera").strip(" ,")

        if "Force Auto" in prompt_source:
            chosen = auto_clean
            mode_tag = "AUTO (Forced)"
        elif "Force Custom" in prompt_source:
            chosen = custom_clean
            mode_tag = "CUSTOM (Forced)"
        else:
            # Smart Override: use custom prompt if anything is typed, else fall back to auto_prompt
            if custom_clean:
                chosen = custom_clean
                mode_tag = "CUSTOM (Smart Override)"
            else:
                chosen = auto_clean
                mode_tag = "AUTO (Custom Empty)"

        if auto_prepend_trigger and trig and chosen:
            if trig.lower() not in chosen.lower():
                chosen = f"{trig}, {chosen}"

        appended_tags = []
        if auto_append_extra_triggers and extra_trigger_tags and chosen:
            for raw_tag in str(extra_trigger_tags).split(","):
                t = raw_tag.strip()
                if not t or t.lower() == trig.lower():
                    continue
                if t.lower() not in chosen.lower():
                    appended_tags.append(t)
            if appended_tags:
                chosen = f"{chosen}, {', '.join(appended_tags)}"

        trig_note = f" | +LoRA triggers: {', '.join(appended_tags)}" if appended_tags else ""
        telemetry = f"🔀 {mode_tag} | {len(chosen.split())}w ({len(chosen)} chars){trig_note}"
        return (chosen, telemetry)
