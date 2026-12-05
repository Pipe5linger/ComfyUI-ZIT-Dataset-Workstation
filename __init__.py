"""
Package : ComfyUI-Vespera-ZIT
Version : 2.0.0 (Phase 1 Ground-Up Overhaul)
Purpose : Unified Synthetic Character LoRA Curation Pipeline
          Features Clean 5-Node Modular Core + Fault-Isolated Legacy Backwards Compatibility.
"""

import sys
import traceback

NODE_CLASS_MAPPINGS = {}
NODE_DISPLAY_NAME_MAPPINGS = {}

# ============================================================================
# 1. THE 5-NODE MODULAR CORE (v2.0)
# ============================================================================
try:
    from .zit_character_profile_node import ZITCharacterProfileNode
    NODE_CLASS_MAPPINGS["ZITCharacterProfileNode"] = ZITCharacterProfileNode
    NODE_DISPLAY_NAME_MAPPINGS["ZITCharacterProfileNode"] = "👑 1. ZIT Character Profile & Invariant Core"
except Exception as e:
    print(f"\n❌ [ComfyUI-Vespera-ZIT] Failed loading ZITCharacterProfileNode: {e}")

try:
    from .zit_matrix_sequencer_node import ZITMatrixSequencerNode
    NODE_CLASS_MAPPINGS["ZITMatrixSequencerNode"] = ZITMatrixSequencerNode
    NODE_DISPLAY_NAME_MAPPINGS["ZITMatrixSequencerNode"] = "👑 2. ZIT 65-Pose Matrix Sequencer (T1-T5)"
except Exception as e:
    print(f"\n❌ [ComfyUI-Vespera-ZIT] Failed loading ZITMatrixSequencerNode: {e}")

try:
    from .zit_prompt_caption_compiler_node import ZITPromptCaptionCompilerNode
    NODE_CLASS_MAPPINGS["ZITPromptCaptionCompilerNode"] = ZITPromptCaptionCompilerNode
    NODE_DISPLAY_NAME_MAPPINGS["ZITPromptCaptionCompilerNode"] = "👑 3. ZIT Prompt & Caption Compiler (Dual-Output)"
except Exception as e:
    print(f"\n❌ [ComfyUI-Vespera-ZIT] Failed loading ZITPromptCaptionCompilerNode: {e}")

try:
    from .zit_hyper_lora_loader_node import ZITHyperLoRALoaderNode
    NODE_CLASS_MAPPINGS["ZITHyperLoRALoader"] = ZITHyperLoRALoaderNode
    NODE_DISPLAY_NAME_MAPPINGS["ZITHyperLoRALoader"] = "👑 4. ZIT Hyper LoRA Loader (Forge)"
except Exception as e:
    print(f"\n❌ [ComfyUI-Vespera-ZIT] Failed loading ZITHyperLoRALoaderNode: {e}")

try:
    from .phase_selector_node import CurationPhaseSelector
    NODE_CLASS_MAPPINGS["CurationPhaseSelector"] = CurationPhaseSelector
    NODE_DISPLAY_NAME_MAPPINGS["CurationPhaseSelector"] = "👑 4b. Curation Phase Selector"
except Exception as e:
    print(f"\n❌ [ComfyUI-Vespera-ZIT] Failed loading CurationPhaseSelector: {e}")

try:
    from .zit_biometric_culling_gate_node import ZITBiometricCullingGateNode
    NODE_CLASS_MAPPINGS["ZITBiometricCullingGateNode"] = ZITBiometricCullingGateNode
    NODE_DISPLAY_NAME_MAPPINGS["ZITBiometricCullingGateNode"] = "👑 5. ZIT Biometric & Quality Culling Gate"
except Exception as e:
    print(f"\n❌ [ComfyUI-Vespera-ZIT] Failed loading ZITBiometricCullingGateNode: {e}")

try:
    from .zit_output_path_node import ZITOutputPathNode
    NODE_CLASS_MAPPINGS["ZITOutputPathNode"] = ZITOutputPathNode
    NODE_DISPLAY_NAME_MAPPINGS["ZITOutputPathNode"] = "📁 0. ZIT Master Output Render Path"
except Exception as e:
    print(f"\n❌ [ComfyUI-Vespera-ZIT] Failed loading ZITOutputPathNode: {e}")

try:
    from .zit_prompt_override_switch_node import ZITPromptOverrideSwitchNode
    NODE_CLASS_MAPPINGS["ZITPromptOverrideSwitchNode"] = ZITPromptOverrideSwitchNode
    NODE_DISPLAY_NAME_MAPPINGS["ZITPromptOverrideSwitchNode"] = "🔀 3b. ZIT Prompt Override Switch (Auto vs Custom)"
except Exception as e:
    print(f"\n❌ [ComfyUI-Vespera-ZIT] Failed loading ZITPromptOverrideSwitchNode: {e}")


# ============================================================================
# 2. LEGACY BACKWARD-COMPATIBILITY WRAPPERS
# Ensures older canvases and benchmark runners load without crashing.
# ============================================================================
try:
    from .zit_nodes import (
        NODE_CLASS_MAPPINGS as ZIT_CLASS_MAPPINGS,
        NODE_DISPLAY_NAME_MAPPINGS as ZIT_DISPLAY_MAPPINGS
    )
    NODE_CLASS_MAPPINGS.update(ZIT_CLASS_MAPPINGS)
    NODE_DISPLAY_NAME_MAPPINGS.update(ZIT_DISPLAY_MAPPINGS)
except Exception:
    pass

try:
    from .prompt_workstation_refactor import RefactoredPromptWorkstation
    NODE_CLASS_MAPPINGS["PromptWorkstation"] = RefactoredPromptWorkstation
    NODE_CLASS_MAPPINGS["RefactoredPromptWorkstation"] = RefactoredPromptWorkstation
    NODE_DISPLAY_NAME_MAPPINGS["PromptWorkstation"] = "Prompt Workstation [Legacy]"
    NODE_DISPLAY_NAME_MAPPINGS["RefactoredPromptWorkstation"] = "Prompt Workstation (Refactored) [Legacy]"
except Exception:
    pass

try:
    from .pose_action_node_refactor import RefactoredPoseActionNode
    NODE_CLASS_MAPPINGS["PoseActionNode"] = RefactoredPoseActionNode
    NODE_CLASS_MAPPINGS["RefactoredPoseActionNode"] = RefactoredPoseActionNode
    NODE_DISPLAY_NAME_MAPPINGS["PoseActionNode"] = "Pose & Action [Legacy]"
    NODE_DISPLAY_NAME_MAPPINGS["RefactoredPoseActionNode"] = "Pose & Action (Refactored) [Legacy]"
except Exception:
    pass

try:
    from .wardrobe_node_refactor import RefactoredWardrobeNode
    NODE_CLASS_MAPPINGS["WardrobeNode"] = RefactoredWardrobeNode
    NODE_CLASS_MAPPINGS["RefactoredWardrobeNode"] = RefactoredWardrobeNode
    NODE_DISPLAY_NAME_MAPPINGS["WardrobeNode"] = "Dynamic Wardrobe [Legacy]"
    NODE_DISPLAY_NAME_MAPPINGS["RefactoredWardrobeNode"] = "Dynamic Wardrobe (Refactored) [Legacy]"
except Exception:
    pass

try:
    from .scene_lighting_node_refactor import RefactoredSceneLightingNode
    NODE_CLASS_MAPPINGS["SceneLightingNode"] = RefactoredSceneLightingNode
    NODE_CLASS_MAPPINGS["RefactoredSceneLightingNode"] = RefactoredSceneLightingNode
    NODE_DISPLAY_NAME_MAPPINGS["SceneLightingNode"] = "Scene & Lighting [Legacy]"
    NODE_DISPLAY_NAME_MAPPINGS["RefactoredSceneLightingNode"] = "Scene & Lighting (Refactored) [Legacy]"
except Exception:
    pass

WEB_DIRECTORY = "./web"

__all__ = ["NODE_CLASS_MAPPINGS", "NODE_DISPLAY_NAME_MAPPINGS", "WEB_DIRECTORY"]
