from pathlib import Path

import mujoco

SRC = Path.home() / "repos/ai_worker/ffw_description/mujoco/ffw_sh5/scene.xml"
OUT = Path("models/ffw_sh5_fixed.xml")

# 손 body 이름 -> 추가할 site 이름
HAND_SITES = {
    "hx5_d20_left_base": "left_hand_ref",
    "hx5_d20_right_base": "right_hand_ref",
}


def remove_free_joints(spec):
    """모든 body를 훑어 자유관절을 찾아 제거한다. 제거한 이름 목록을 반환."""
    targets = []
    for body in spec.bodies:
        for joint in body.joints:
            if joint.type == mujoco.mjtJoint.mjJNT_FREE:
                targets.append((body.name, joint))
    removed = []
    for body_name, joint in targets:
        removed.append(f"{body_name} (joint: {joint.name})")
        spec.delete(joint)
    return removed


def add_hand_sites(spec):
    added = []
    for body_name, site_name in HAND_SITES.items():
        body = spec.body(body_name)
        if body is None:
            raise RuntimeError(f"손 body를 찾을 수 없음: {body_name}")
        body.add_site(name=site_name, pos=[0.0, 0.0, 0.0])
        added.append(f"{body_name} -> {site_name}")
    return added


def main():
    if not SRC.exists():
        raise FileNotFoundError(SRC)

    spec = mujoco.MjSpec.from_file(str(SRC))

    # meshdir는 원본 기준 상대 경로라서, 저장 위치가 바뀌면 깨진다.
    # 절대 경로로 고정해서 어디서든 메시를 찾게 한다.
    mesh_root = (SRC.parent / "../..").resolve()
    spec.meshdir = str(mesh_root)

    removed = remove_free_joints(spec)
    added = add_hand_sites(spec)

    model = spec.compile()
    print("== 변경 내용 ==")
    print("제거한 자유관절:", removed or "없음 (이미 고정된 모델이거나 탐색 실패)")
    print("추가한 site:", added)
    print()
    print("== 컴파일 결과 ==")
    print(f"nq={model.nq} nv={model.nv} nsite={model.nsite}")
    print(f"nq - nv = {model.nq - model.nv} (자유관절이 없으면 0)")

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(spec.to_xml())
    print(f"\n저장: {OUT.resolve()}")


if __name__ == "__main__":
    main()