"""SH5 모델 구조 조사.

출력 내용
- 요약: nq, nv, nu, njnt, nbody, nsite, 자유관절 개수
- 관절 표: 이름, 종류, 위치/속도 인덱스, 가동 범위, 소속 body
- 액추에이터 표: 제어하는 관절, 게인(Kp), 제어 범위
- body 트리: 부모-자식 구조, 자유관절이 있는 body 표시
- 손 기준 body의 부모 체인과 직접 자식

실행: uv run python inspect_model.py [scene.xml 경로]
원본 XML은 읽기만 하고 수정하지 않는다.
"""

import sys
from pathlib import Path

import mujoco

DEFAULT_XML = Path.home() / "repos/ai_worker/ffw_description/mujoco/ffw_sh5/scene.xml"
KEY_BODIES = ["hx5_d20_left_base", "hx5_d20_right_base"]


def obj_name(model, obj_type, idx):
    name = mujoco.mj_id2name(model, obj_type, idx)
    return name if name else f"<unnamed:{idx}>"


def joint_kind(model, j):
    return mujoco.mjtJoint(int(model.jnt_type[j])).name.replace("mjJNT_", "")


def print_summary(model):
    free_count = sum(
        1 for j in range(model.njnt) if model.jnt_type[j] == mujoco.mjtJoint.mjJNT_FREE
    )
    print("== 요약 ==")
    print(
        f"nq={model.nq} nv={model.nv} nu={model.nu} "
        f"njnt={model.njnt} nbody={model.nbody} nsite={model.nsite}"
    )
    print(f"nq - nv = {model.nq - model.nv} (자유관절 1개당 1 증가, 추정 개수: {free_count})")
    print(f"timestep={model.opt.timestep} gravity={model.opt.gravity}")
    print()


def print_joints(model):
    print("== 관절 ==")
    print(f"{'idx':>3} {'name':<24} {'kind':<7} {'qadr':>4} {'dadr':>4} {'range':<22} body")
    for j in range(model.njnt):
        name = obj_name(model, mujoco.mjtObj.mjOBJ_JOINT, j)
        if model.jnt_limited[j]:
            rng = f"[{model.jnt_range[j, 0]:.3f}, {model.jnt_range[j, 1]:.3f}]"
        else:
            rng = "none"
        body = obj_name(model, mujoco.mjtObj.mjOBJ_BODY, model.jnt_bodyid[j])
        print(
            f"{j:>3} {name:<24} {joint_kind(model, j):<7} "
            f"{model.jnt_qposadr[j]:>4} {model.jnt_dofadr[j]:>4} {rng:<22} {body}"
        )
    print()


def print_actuators(model):
    print("== 액추에이터 ==")
    for a in range(model.nu):
        name = obj_name(model, mujoco.mjtObj.mjOBJ_ACTUATOR, a)
        j = model.actuator_trnid[a, 0]
        joint = obj_name(model, mujoco.mjtObj.mjOBJ_JOINT, j)
        kp = model.actuator_gainprm[a, 0]
        bias = model.actuator_biasprm[a, :3]
        ctrl = model.actuator_ctrlrange[a]
        print(
            f"{a:>3} {name:<24} -> {joint:<22} "
            f"gain={kp:<8.1f} bias={bias} ctrlrange={ctrl}"
        )
    print()


def body_has_free_joint(model, b):
    start = model.body_jntadr[b]
    count = model.body_jntnum[b]
    return any(
        model.jnt_type[j] == mujoco.mjtJoint.mjJNT_FREE
        for j in range(start, start + count)
    )


def print_tree(model, body=0, depth=0):
    if body == 0 and depth == 0:
        print("== body 트리 (자유관절은 [FREE] 표시) ==")
    name = obj_name(model, mujoco.mjtObj.mjOBJ_BODY, body)
    mark = " [FREE]" if body_has_free_joint(model, body) else ""
    print(f"{'  ' * depth}{name}{mark}")
    for child in range(model.nbody):
        if child != body and model.body_parentid[child] == body:
            print_tree(model, child, depth + 1)
    if body == 0 and depth == 0:
        print()


def print_key_bodies(model):
    print("== 손 기준 body 확인 ==")
    for bname in KEY_BODIES:
        b = mujoco.mj_name2id(model, mujoco.mjtObj.mjOBJ_BODY, bname)
        if b < 0:
            print(f"{bname}: 없음")
            continue
        chain = []
        cur = b
        while cur != 0:
            chain.append(obj_name(model, mujoco.mjtObj.mjOBJ_BODY, cur))
            cur = model.body_parentid[cur]
        chain.append(obj_name(model, mujoco.mjtObj.mjOBJ_BODY, 0))
        children = [
            obj_name(model, mujoco.mjtObj.mjOBJ_BODY, c)
            for c in range(model.nbody)
            if c != b and model.body_parentid[c] == b
        ]
        print(bname)
        print("  부모 체인: " + " <- ".join(chain))
        print("  직접 자식: " + (", ".join(children) or "없음"))
    print()


def main():
    xml = Path(sys.argv[1]).expanduser() if len(sys.argv) > 1 else DEFAULT_XML
    if not xml.exists():
        print(f"파일 없음: {xml}")
        return 1
    print(f"MuJoCo {mujoco.__version__} / {xml}\n")
    model = mujoco.MjModel.from_xml_path(str(xml))
    print_summary(model)
    print_joints(model)
    print_actuators(model)
    print_tree(model)
    print_key_bodies(model)
    return 0


if __name__ == "__main__":
    sys.exit(main())