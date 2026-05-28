# Deprecated Generated-Model Workflow Archive

This archive contains the earlier from-scratch COMSOL Java API workflow.

That workflow demonstrated Java API feasibility by generating COMSOL models from scratch, compiling them, and running small automated cases. It was replaced by the verified-base-model route after manual boundary-condition inspection showed that boundary assignment can be fragile when geometry and physics are generated entirely from Java.

The active workflow now loads the manually verified `comsol/base_model_verified.mph`, updates parameters with explicit physical units, solves, and exports COMSOL-evaluated results. The files in this archive are retained for history and traceability only.

Do not use this archived workflow as the primary simulation route, and do not use archived small-sweep outputs as active training data.
