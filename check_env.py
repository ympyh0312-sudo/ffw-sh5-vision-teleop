import importlib
import importlib.metadata as md
import sys

PACKAGES = [
    ("mujoco", "mujoco"),
    ("mink", "mink"),
    ("mediapipe", "mediapipe"),
    ("cv2", "opencv-python"),
]

def check_python() -> bool:
    ok = sys.version_info >= (3, 11)
    status = "OK" if ok else "FAIL (3.11 이상 필요)"
    print(f"[python]    {sys.version.split()[0]:<10} {status}")
    return ok


def check_imports() -> bool:
    all_ok = True
    for module_name, dist_name in PACKAGES:
        try:
            importlib.import_module(module_name)
            version = md.version(dist_name)
            print(f"[import]    {module_name:<10} {version:<10} OK")
        except Exception as e:
            all_ok = False
            print(f"[import]    {module_name:<10} FAIL: {type(e).__name__}: {e}")
    return all_ok


def check_mujoco() -> bool:
    try:
        import mujoco

        xml = """
        <mujoco>
          <worldbody>
            <body>
              <freejoint/>
              <geom size="0.1" mass="1"/>
            </body>
          </worldbody>
        </mujoco>
        """
        model = mujoco.MjModel.from_xml_string(xml)
        data = mujoco.MjData(model)
        mujoco.mj_step(model, data)
        print(f"[mujoco]    step OK (nq={model.nq}, nv={model.nv})")
        return True
    except Exception as e:
        print(f"[mujoco]    FAIL: {type(e).__name__}: {e}")
        return False


def check_mediapipe_tasks() -> bool:
    try:
        from mediapipe.tasks import python as mp_python
        from mediapipe.tasks.python import vision

        assert hasattr(vision, "HandLandmarker"), "HandLandmarker 없음"
        assert hasattr(vision, "HandLandmarkerOptions"), "HandLandmarkerOptions 없음"
        assert hasattr(mp_python, "BaseOptions"), "BaseOptions 없음"
        print("[mediapipe] Tasks API (HandLandmarker) OK")
        return True
    except Exception as e:
        print(f"[mediapipe] FAIL: {type(e).__name__}: {e}")
        return False


def check_mink() -> bool:
    try:
        import mink

        for name in ("Configuration", "FrameTask", "PostureTask", "solve_ik"):
            assert hasattr(mink, name), f"mink.{name} 없음"
        print("[mink]      Configuration / FrameTask / PostureTask / solve_ik OK")
        return True
    except Exception as e:
        print(f"[mink]      FAIL: {type(e).__name__}: {e}")
        return False


def main() -> int:
    print("=== 환경 점검 ===")
    results = {
        "python": check_python(),
        "imports": check_imports(),
        "mujoco": check_mujoco(),
        "mediapipe": check_mediapipe_tasks(),
        "mink": check_mink(),
    }

    failed = [name for name, ok in results.items() if not ok]
    print("=" * 15)
    if failed:
        print(f"실패 항목: {', '.join(failed)}")
        return 1
    print("모든 항목 통과")
    return 0


if __name__ == "__main__":
    sys.exit(main())