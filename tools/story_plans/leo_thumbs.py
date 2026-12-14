import sys, os
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # project folder
sys.path.insert(0, os.path.join(ROOT, "bounce", "tools"))
import thumb, act
sw, ra = act.overhead(35)
print("overhead", sw, ra)
thumb.CHARS = {
    "leo_smug": dict(avatar="red", face="smug",
        pose={"arms.swing": (72, 80), "arms.twist": (62, 58), "head.tilt": -9, "head.nod": -6, "torso.roll": -4}, yaw=-12),
    "leo_joy": dict(avatar="red", face="joy",
        pose={"rarm.swing": sw, "rarm.raise": ra, "larm.swing": sw, "larm.raise": ra, "head.nod": -6}, yaw=6),
    "leo_point": dict(avatar="red", face="grin",
        pose={"rarm.swing": 92, "rarm.raise": -6, "larm.swing": 0, "head.tilt": 6, "head.nod": -4}, yaw=-8),
}
sys.argv = ["thumb.py", "render", "--res", "2400", "--samples", "96", "--only", "leo_joy"]
thumb.main()
