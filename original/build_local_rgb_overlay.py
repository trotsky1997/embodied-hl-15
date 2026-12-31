#!/usr/bin/env python3
"""Generate the independently authored RGB reliability overlay from an exact local policy.
No upstream file, source diff, or context excerpt is bundled. The user supplies
their own pinned checkout. This does not install or grant rights to upstream.
"""
import argparse
import ast
import hashlib
import subprocess
from pathlib import Path

PINNED_COMMIT = "e95d4ab2b841a7b1eec80c48d42be0c1657407fc"
UPSTREAM = "eac70d855c96e0fdb0126d4ca84841c74f158287ad896e0e31900e9ffad78f33"
STRICT = "e118e4e06841f7efc2e504a612e23e2122dfed8efd58830e7fb2407eb0b1638e"
RESULT = "60b97ac1739194446c842f384bda7ed696ac3a90c08a1df87618840ca38e62f1"


def sha(data):
    return hashlib.sha256(data).hexdigest()


def apply_changes(text, edits):
    """1-indexed original lines; last is exclusive. Apply from bottom up."""
    lines = text.splitlines(keepends=True)
    for start, last, replacement in sorted(edits, reverse=True):
        lines[start - 1:last - 1] = replacement.splitlines(keepends=True)
    return "".join(lines)


def expression(text, line, node_type=ast.Assign):
    match = [node for node in ast.walk(ast.parse(text))
             if isinstance(node, node_type) and node.lineno == line]
    if len(match) != 1:
        raise ValueError(f"Ambiguous expected AST node at {line}")
    return match[0]


def optimize_interpolation(text):
    # Independently authored vectorized evaluation of the local interpolation,
    # retaining exact scalar cosine evaluations in a cache.
    factor = ast.get_source_segment(text, expression(text, 17).value)
    return apply_changes(text, [
        (1, 1, "import numpy as np\n_F={}\n"),
        (16, 19,
         f"      if n not in _F:_F[n]=np.array([{factor} for k in range(1,n+1)])[:,None]\n"
         "      for v in (np.asarray(a)+_F[n]*(np.asarray(b)-a)).tolist():\n"
         "        u[i]=v\n"),
    ])


def overlay(text):
    # Preserve original arithmetic and target constants by reading the local AST.
    yaw_call = expression(text, 48).value
    yaw_gen = yaw_call.args[0]
    score = ast.get_source_segment(text, yaw_gen.elt.elts[0])
    # Derive the two existing symmetry enumeration clauses locally.
    # The pinned source contains a line-broken generator expression.
    clauses = ast.get_source_segment(text, yaw_call).splitlines()[1:]
    enum = "\n".join("       " + part.strip() for part in clauses)
    az_fn = expression(text, 44, ast.FunctionDef)
    az = ast.get_source_segment(text, az_fn.body[0].value)
    p_xy = ast.get_source_segment(text, expression(text, 65).value.elts[0])
    q_xy = ast.get_source_segment(text, expression(text, 66).value.elts[0])
    assignments = expression(text, 40).value
    initial_arm = ast.get_source_segment(text, assignments.body)
    helper = '''"""Source-level static calibrated yaw planning helpers, no simulator API or runtime state."""
from math import atan2,asin,hypot,pi

def wrist6(i,x,y,t):
    """x/y in mm and yaw in rad; same fixed robot mount and offset calibration."""
    x-= (2*i-1)*114
    y+=337
    horizontal=hypot(x,y)
    if horizontal<=1.4165:return float('inf')
    return atan2(y,x)-asin(1.4165/horizontal)-pi/2-t

def margin(i,start,waypoints):
    """Conservative static feasibility on linear Cartesian/yaw segments.
    Geometry is public arm calibration; no joints observed or simulator accessed.
    start and waypoints are (complex XY in mm, yaw in radians).
    """
    margin=3.14
    p,t=start
    for q,v in waypoints:
        # The actual cosine interpolation traverses this straight segment.
        for k in range(33):
            alpha=k/32
            xy=p+(q-p)*alpha;ang=t+(v-t)*alpha
            margin=min(margin,3.14-abs(wrist6(i,xy.real,xy.imag,ang)))
        p,t=q,v
    return margin

def choose_yaws(i,start,home,p,r,y,t,score):
    # Both gripper fingers are symmetric. Keep the same parity relation
    # between pickup and target so that object orientation is unchanged.
    candidates=sorted((score(a,b),a,b)
@LOCAL_ENUM@
    def feasible(a,b):
        return margin(i,start,[(p,a),(y,b),home])
    _,a,b=candidates[0]
    # Do not change existing feasible paths; inspect others only on predicted limit.
    if feasible(a,b)>.002:return a,b
    good=[(score(a,b),a,b) for _,a,b in candidates if feasible(a,b)>.002]
    if good:
        _,a,b=min(good);return a,b
    _,a,b=max((feasible(a,b),a,b) for _,a,b in candidates)
    return a,b

def choose_lid(i,start,home,p,q,t):
    old=[(p,t),(q,t),home]
    if margin(i,start,old)>.002:return t
    candidates=[t+k*pi for k in range(-2,3)]
    good=[v for v in candidates if margin(i,start,[(p,v),(q,v),home])>.002]
    return min(good,key=lambda v:abs(v-t)) if good else max(candidates,key=lambda v:margin(i,start,[(p,v),(q,v),home]))


'''
    helper = helper.replace("@LOCAL_ENUM@", enum)
    arm = f'''  assignment=[{initial_arm} for j in range(len(items))]
  if row:
    # Do not reach across the opposite robot's base for a quota of exactly
    # two objects per arm. Keep both arms active for the bimanual objective.
    for j,(p,_) in enumerate(items):
      if p.real>114:assignment[j]=1
      elif p.real<-114:assignment[j]=0
    if len(set(assignment))<2:
      old=assignment[0];j=min(range(len(items)),key=lambda j:abs(items[j][0].real))
      assignment[j]=1-old
  swap=False
  if task=='buds':
    def assignment_margin(swap):
      margins=[]
      for j,(p,r) in enumerate(items):
        i=j^swap
        y=x+(j-.5)*32*exp(1j*t)
        az0=lambda p:{az}
        score=lambda a,b:{score.replace('az(', 'az0(')}
        a,b=choose_yaws(i,home[i][:2],home[i][:2],p,r,y,t,score)
        margins.append(margin(i,home[i][:2],[(p,a),(y,b),home[i][:2]]))
      return min(margins)
    swap=assignment_margin(False)<.002 and assignment_margin(True)>.002
'''
    return apply_changes(text, [
        (7, 7, helper),
        (13, 13, "  retries=0\n"),
        (18, 18, '      speed=1.18 if task=="jepa" and retries else 1.0\n      n=max(8,ceil(n/speed))\n'),
        (39, 39, arm),
        (40, 41, "    i=assignment[j] if row else (j^swap)\n"),
        (48, 51, f"      score=lambda a,b:{score}\n"
                  "      a,b=choose_yaws(i,(1000*complex(*u[i][:2]),u[i][3]),home[i][:2],p,r,y,t,score)\n"),
        (57, 57, "      retries+=1\n"),
        (65, 67, f"    p0,q0={p_xy},{q_xy}\n"
                  "    lid_t=choose_lid(1,(1000*complex(*u[1][:2]),u[1][3]),home[1][:2],p0,q0,t)\n"
                  "    p=p0,lid_t\n"
                  "    q=q0,lid_t\n"),
    ])


def transform(data):
    digest = sha(data)
    text = data.decode("utf-8")
    if digest == UPSTREAM:
        text = optimize_interpolation(text)
        if sha(text.encode()) != STRICT:
            raise ValueError("Interpolation verification failed")
    elif digest != STRICT:
        raise ValueError("Unrecognized source hash; no transformation performed")
    new = overlay(text).encode()
    if sha(new) != RESULT:
        raise ValueError("Final hash mismatch; no output written")
    ast.parse(new.decode())
    return new


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="Local pinned rgb/policy.py")
    parser.add_argument("output", type=Path, help="New file; must not exist")
    args = parser.parse_args()
    src = args.input.resolve()
    if src.name != "policy.py" or src.parent.name != "rgb":
        parser.error("Input must be a local rgb/policy.py")
    data = src.read_bytes()
    if sha(data) == UPSTREAM:
        head = subprocess.check_output(
            ["git", "-C", str(src.parent.parent), "rev-parse", "HEAD"],
            text=True).strip()
        if head != PINNED_COMMIT:
            parser.error("The upstream checkout is not the pinned commit")
    output = transform(data)
    with args.output.open("xb") as handle:
        handle.write(output)
    print(RESULT, args.output)


if __name__ == "__main__":
    main()
