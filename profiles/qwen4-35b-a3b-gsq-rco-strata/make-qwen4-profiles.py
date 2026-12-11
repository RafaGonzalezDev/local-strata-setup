"""Write the Strata Qwen4 profiles (launcher .cmd + run config .json) of the GSQ-RCO IQ3_XXS build.

Based on the run config `strata install` wrote (appdata/Local/Strata/install/strata-qwen4-35b-a3b-gsq-rco-iq3_xxs.json).
Only the GSQ-RCO IQ3_XXS build is part of this setup. Since 2026-12-11 only the vision-1M profile remains, at a
1536 MiB VRAM reserve (the text and smaller vision profiles were retired).
"""
import json
from pathlib import Path

ROOT = Path(r"D:\LLM")
MODEL_ID = "qwen4-35b-a3b-gsq-rco-strata"
ABOUT = "Qwen4 35B A3B GSQ-RCO IQ3_XXS (ISTA-DASLab GGUF), served by Strata's strata-q4-lite engine (official GGUF build)."
# Strata 0.2.29 (Control and strata-q4-lite 0.1.77), the first with the DFlash2 drafter for Qwen4. A second entry
# would write fallback profiles: give it a "suffix" such as "-0.2.29", which goes on its file and log names.
RUNTIMES = {
    "0.2.29": {"terminal": "0.1.77", "engine": "0.1.77-windows-x86_64-cuda-cuda13", "suffix": ""},
}
MODEL = ROOT / "models" / "qwen4-35b-a3b-gsq-rco"
TRUNK = MODEL / "trunk40-GSQ-RCO-IQ3_XXS.gguf"
PACK = MODEL / "strata-data" / "packs" / "qwen4-35b-a3b-gsq-rco-iq3_xxs"
# The n-gram (PLE) table at Q8_0, the one Strata's Control pairs with the GSQ-RCO builds.
PLE = MODEL / "Qwen4-35B-A3B-ngram-Q8_0.gguf"
MMPROJ = MODEL / "mmproj-BF16.gguf"
CONTEXTS = {"1m": 1048576}

LAUNCHER = r"""@echo off
setlocal
for %%I in ("%~dp0..\..\..\..") do set "LLM_ROOT=%%~fI"

rem {about}
rem {mode_line}
rem Reasoning follows each request's reasoning_effort (off, low, high or xhigh; medium is read as high, none as off); the default is high.
rem The run config beside this file holds the engine arguments (model, context, K/V cache, DFlash2 drafter); its paths are absolute under D:\LLM.
set "STRATA_ROOT=%LLM_ROOT%\runtimes\strata\{runtime}"
set "TERMINAL=%STRATA_ROOT%\appdata\Local\Strata\terminal\{terminal}"
set "PYTHON=%TERMINAL%\python\python.exe"
set "SERVER_SCRIPT=%TERMINAL%\serve\server.py"
set "ENGINE_CONFIG=%~dp0{config}"

rem Strata finds its engine component, settings and state through these folders; they stay inside its runtime folder.
set "LOCALAPPDATA=%STRATA_ROOT%\appdata\Local"
set "APPDATA=%STRATA_ROOT%\appdata\Roaming"
set "STRATA_DATA_DIR=%STRATA_ROOT%\appdata\Local\Strata"
set "STRATA_SETTINGS_FILE=%STRATA_ROOT%\appdata\Roaming\Strata\settings.json"
set "STRATA_HOME=%STRATA_ROOT%\home"

rem Network: listens on all interfaces; private trusted network only, no authentication.
set "NETWORK_ARGS=--host 0.0.0.0 --port 8080"

if not exist "%LLM_ROOT%\logs\strata" mkdir "%LLM_ROOT%\logs\strata"
pushd "%TERMINAL%"
"%PYTHON%" "%SERVER_SCRIPT%" --engine strata --config "%ENGINE_CONFIG%" %NETWORK_ARGS%
set "EXIT_CODE=%ERRORLEVEL%"
popd
endlocal & exit /b %EXIT_CODE%
"""


def engine_args(ctx, vision):
    # --ple-io direct: the engram table is always read from the SSD (user's choice, 2026-12-04); by default the
    # residency policy loads it into RAM when it fits (20.3 GiB for this Q8_0 table).
    args = ["--pack", str(PACK), "--native", str(TRUNK), "--native-dense-gguf", str(TRUNK), "--ple-gguf", str(PLE), "--ple-io", "direct",
            "--expert-profile", str(MODEL / "expert-profile-40x256.bin"), "--expert-cache", "auto", "--prefill", "4096",
            # 1536 (user's choice, 2026-12-11): the A/B (1024 / 1216 / 1536 / 2048) showed 1536 over 1216 is noise
            # (~0.8 %), and 1536 keeps ~1.85 GiB of VRAM free at load so apps opened after launch stay above the
            # ~1024 MiB floor below which Windows moves GPU memory to RAM. 1216 is the value Strata suggests, but it
            # leaves only ~1.5 GiB, which the apps can eat below that floor.
            "--vram-reserve-mib", "1536", "--kv", "int8"]
    if vision:
        args.append("--vision")
    # --kv-resident 32768: qwen4_family.kv_resident_args(15.9 GB VRAM, 62 GB RAM, ctx, kv=int8) gives 32768 at 131K, 262K, 512K and 1M.
    return args + ["--spec", "2", "--max-context", str(ctx), "--kv-resident", "32768"]


def run_config(label, ctx, vision, version, rt):
    name = f"{MODEL_ID}-{'vision-' if vision else ''}{label}"
    args = engine_args(ctx, vision)
    strata = ROOT / "runtimes" / "strata" / version / "appdata" / "Local" / "Strata"
    engine = strata / "components" / "shapes" / "q4_lite" / "engine" / rt["engine"]
    # model_name is the key of Strata's build (qwen4_family.build_of_model_name); the profile's own name is the alias
    # the clients use (listed in /v1/models). ui_thinking_written and state_epoch are keys the installer writes: the
    # thinking switch as written, so serve keeps reading `effort` first, and the defaults generation (read only by
    # setup and launch).
    cfg = {"exe": "component:strata-q4-lite", "args": args, "cwd": str(strata / "terminal" / rt["terminal"]), "tokenizer": str(PACK / "tokenizer"),
           "model_name": "qwen4-35b-a3b-gsq-rco-iq3_xxs", "aliases": [name], "arch": "qwen4exp_q4_lite",
           "log": str(ROOT / "logs" / "strata" / f"{name}{rt['suffix']}.log"), "lib_dirs": [],
           # "dflash2" (user's choice, 2026-12-08): the server starts the engine with the pack `strata drafting fetch`
           # left in strata-data/dflash2, found from --pack. The MTP drafter (mtp-rt-blk40) stays on disk but is in no
           # profile: with no qwen4_mtp key a start whose pack cannot be used runs without a drafter, and says so.
           # The model's page says how to bring the MTP back.
           "port": 8080, "drafting": "dflash2", "effort": "high", "thinking": "on", "ui_thinking_written": "on"}
    if vision:
        cfg["vision"] = {"exe": str(engine / "strata-vision.exe"), "mmproj": str(MMPROJ), "model": str(TRUNK),
                         "gpu": False, "max_tokens": 300, "threads": 8}
    cfg.update({"parallel": 1, "gpu": 0, "gpus_asked": True, "host": "0.0.0.0", "open_browser": False,
                "shape_title": "Qwen Qwen4-35B-A3B", "args_written": args, "state_epoch": 1})
    return name, cfg


out = ROOT / "strata" / "scripts" / "models" / MODEL_ID
out.mkdir(parents=True, exist_ok=True)
for version, rt in RUNTIMES.items():
    for label, ctx in CONTEXTS.items():
        # Single vision-1M profile (user's choice, 2026-12-11): the text profiles and the smaller vision contexts
        # were retired; the two launchers of the trim collapsed into this one at the 1536 MiB reserve.
        name, cfg = run_config(label, ctx, True, version, rt)
        stem = f"vision-{label}{rt['suffix']}"
        config = f"{stem}.json"
        (out / config).write_text(json.dumps(cfg, indent=2) + "\n", encoding="utf-8")
        mode = "Text and pictures (mmproj-BF16.gguf, read on the CPU by strata-vision)" + f", {ctx} tokens of context."
        text = LAUNCHER.format(about=ABOUT, mode_line=mode, config=config, runtime=version, terminal=rt["terminal"])
        (out / f"{stem}.cmd").write_bytes(text.replace("\n", "\r\n").encode("ascii"))
        print(out / f"{stem}.cmd", name)
