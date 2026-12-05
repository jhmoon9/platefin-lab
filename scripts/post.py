#!/usr/bin/env python3
"""Post-processing for the plate-fin air passage case (OpenFOAM v2512).

Usage
    python3 post.py CASE [CASE ...] [-o OUTDIR] [--no-plots]

For every case the script reads
    postProcessing/wallHeatFlux, inletMassFlow, outletBulkT,
                   inletMeanP, outletMeanP, solverInfo   (function objects)
    constant/thermophysicalProperties, constant/polyMesh
    the newest result folder (T, U, p, C)
    log.buoyantSimpleFoam                                (iterations, CPU time)
prints one table row per case and writes
    OUTDIR/summary.csv           every number in the table, plus case data
    OUTDIR/<case>_field.png      temperature field, bulk T and local Nu
    OUTDIR/<case>_residuals.png  convergence history
    OUTDIR/parametric.png        Q and pressure drop versus U (2+ cases)
The mesh is 1 m deep (z), so all heat rates are W per 1 m of fin height.
The table and summary.csv need only the Python standard library; the
figures also need numpy and matplotlib.

Energy balance: Q_wall (heat from the fins) = Q_bulk (heat carried out of
the outlet) + Q_in (heat conducted back out through the inlet face, which
is held at the inlet air temperature) + a small rest.  Q_in is computed
the way the solver does it, k |Sf| (T_cell - T_face)/d for every inlet face.

Pressure drop: dp = p_in - p_out (static pressure, area averages).  With
gravity on (constant/g not zero) dp also contains the hydrostatic part;
the table then adds dp_rgh, the same difference of p_rgh = p - rho*g*h.
"""

import argparse
import csv
import glob
import math
import os
import re
import sys

RU = 8314.46261815324   # universal gas constant [J/(kmol K)] (OpenFOAM value)
NUM = r'[-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?'
VEC = re.compile(r'\(\s*(' + NUM + r')\s+(' + NUM + r')\s+(' + NUM
                 + r')\s*\)')
LIST_START = re.compile(r'(\d+)\s*\(')
FACE = re.compile(r'(\d+)\s*\(([^()]*)\)')
HERE = os.path.dirname(os.path.abspath(__file__))
SOLVER_LOG = 'log.buoyantSimpleFoam'
INSTALL = ('sudo apt update && sudo apt install -y --no-install-recommends '
           'python3-numpy python3-matplotlib')
NAN = float('nan')

# reference palette (validated): slot 1 blue, slot 2 orange, slot 3 aqua
C_CFD, C_REF1, C_REF2, C_REF3 = '#257de0', '#f47230', '#00b894', '#f2a600'
INK, INK2, GRID, AXIS = '#191919', '#666666', '#e7e7e7', '#c2c2c2'


class CaseError(Exception):
    pass


# ---------------------------------------------------------------- readers --
def read_text(path):
    if not os.path.isfile(path):
        raise CaseError('missing file: ' + path)
    with open(path, 'r', errors='replace') as f:
        return f.read()


def strip_comments(s):
    s = re.sub(r'/\*.*?\*/', ' ', s, flags=re.S)
    return re.sub(r'//[^\n]*', ' ', s)


def after_header(s):
    """Index just after the FoamFile { ... } header (0 if there is none)."""
    i = s.find('FoamFile')
    return s.index('}', i) + 1 if i >= 0 else 0


def dict_number(text, key):
    m = re.search(r'(?<![A-Za-z0-9_])' + re.escape(key) + r'\s+(' + NUM
                  + r')\s*;', text)
    return float(m.group(1)) if m else None


def time_dirs(path):
    """Numeric sub-folders of path, sorted by value (as strings)."""
    out = []
    for d in os.listdir(path):
        try:
            t = float(d)
        except ValueError:
            continue
        if os.path.isdir(os.path.join(path, d)):
            out.append((t, d))
    return [d for _, d in sorted(out)]


def parse_list(kind, n, s, start):
    """n values of an ASCII list whose '(' ends just before s[start]:
    floats for 'scalar', 3-tuples for 'vector'."""
    if kind == 'scalar':
        vals = [float(v) for v in s[start:s.index(')', start)].split()]
    else:
        vals = []
        for m in VEC.finditer(s, start):
            vals.append((float(m.group(1)), float(m.group(2)),
                         float(m.group(3))))
            if len(vals) == n:
                break
    if len(vals) != n:
        raise CaseError('list length %d, expected %d' % (len(vals), n))
    return vals


def read_internal(path):
    """internalField of an ASCII field file (list of floats or 3-tuples)."""
    s = read_text(path)
    m = re.search(r'internalField\s+nonuniform\s+List<(scalar|vector)>\s*'
                  r'(\d+)\s*\(', s)
    if not m:
        raise CaseError('no nonuniform internalField in %s (writeFormat '
                        'must be ascii)' % path)
    return parse_list(m.group(1), int(m.group(2)), s, m.end())


def read_patch_value(path, patch):
    """'value' entry of one patch: float, 3-tuple, list, or None."""
    s = read_text(path)
    b = s.find('boundaryField')
    m = (re.search(r'(?<![A-Za-z0-9_])' + re.escape(patch) + r'\s*\{', s[b:])
         if b >= 0 else None)
    if not m:
        return None
    start = end = b + m.end()
    depth = 1
    while depth and end < len(s):
        if s[end] == '{':
            depth += 1
        elif s[end] == '}':
            depth -= 1
        end += 1
    block = s[start:end - 1]
    m = re.search(r'\bvalue\s+nonuniform\s+List<(scalar|vector)>\s*(\d+)'
                  r'\s*\(', block)
    if m:
        return parse_list(m.group(1), int(m.group(2)), block, m.end())
    m = re.search(r'\bvalue\s+uniform\s+(\([^)]*\)|' + NUM + r')', block)
    if m:
        v = m.group(1)
        if v.startswith('('):
            return tuple(float(x) for x in v.strip('()').split())
        return float(v)
    return None


def mesh_file(case, name):
    return os.path.join(case, 'constant', 'polyMesh', name)


def read_points(case):
    s = read_text(mesh_file(case, 'points'))
    m = LIST_START.search(s, after_header(s))
    if not m:
        raise CaseError('cannot read mesh points (writeFormat must be ascii)')
    return parse_list('vector', int(m.group(1)), s, m.end())


def read_labels(path):
    s = read_text(path)
    m = LIST_START.search(s, after_header(s))
    if not m:
        raise CaseError('cannot read ' + path)
    return [int(v) for v in s[m.end():s.index(')', m.end())].split()]


def read_faces(path, start, n):
    """Point labels of faces start .. start+n-1 of an ASCII faceList."""
    s = read_text(path)
    m = LIST_START.search(s, after_header(s))
    out = []
    if m:
        for i, f in enumerate(FACE.finditer(s, m.end())):
            if i >= start:
                out.append([int(v) for v in f.group(2).split()])
                if len(out) == n:
                    break
    if len(out) != n:
        raise CaseError('cannot read faces %d..%d of %s'
                        % (start, start + n - 1, path))
    return out


def read_boundary(case):
    """{patch name: (nFaces, startFace)}"""
    s = strip_comments(read_text(mesh_file(case, 'boundary')))
    out = {}
    for m in re.finditer(r'(\w+)\s*\{([^{}]*)\}', s[after_header(s):]):
        nf = dict_number(m.group(2), 'nFaces')
        sf = dict_number(m.group(2), 'startFace')
        if nf is not None and sf is not None:
            out[m.group(1)] = (int(nf), int(sf))
    return out


def read_props(case):
    t = strip_comments(read_text(os.path.join(
        case, 'constant', 'thermophysicalProperties')))
    p = {k: dict_number(t, k) for k in ('Cp', 'mu', 'Pr', 'molWeight')}
    missing = [k for k, v in p.items() if v is None]
    if missing:
        raise CaseError('thermophysicalProperties: cannot find ' +
                        ', '.join(missing))
    return p


def fo_file(case, name):
    base = os.path.join(case, 'postProcessing', name)
    if not os.path.isdir(base) or not time_dirs(base):
        raise CaseError('missing postProcessing/%s (the function object "%s"'
                        ' in system/controlDict writes it)' % (name, name))
    files = glob.glob(os.path.join(base, time_dirs(base)[-1], '*.dat'))
    if not files:
        raise CaseError('no .dat file in postProcessing/' + name)
    return max(files, key=os.path.getmtime)


def read_dat(path):
    header, rows = None, []
    with open(path) as f:
        for line in f:
            if line.startswith('#'):
                p = line[1:].split()
                if p and p[0] == 'Time':
                    header = p
            elif line.strip():
                rows.append(line.split())
    if header is None or not rows:
        raise CaseError('empty function-object file ' + path)
    return header, rows


def fo_last(case, name, column):
    header, rows = read_dat(fo_file(case, name))
    if column not in header:
        raise CaseError('%s: no column %s (found %s)'
                        % (name, column, ' '.join(header)))
    return float(rows[-1][header.index(column)])


def wall_heat(case):
    """Sum of the 'integral' column over all patches at the last time."""
    header, rows = read_dat(fo_file(case, 'wallHeatFlux'))
    last = rows[-1][0]
    j = header.index('integral')
    return sum(float(r[j]) for r in rows if r[0] == last)


def log_info(case):
    info = {'converged': False, 'iterations': None, 'cpu_s': None}
    path = os.path.join(case, SOLVER_LOG)
    if not os.path.isfile(path):
        return info
    s = read_text(path)
    m = re.search(r'SIMPLE solution converged in (\d+) iterations', s)
    if m:
        info['converged'] = True
        info['iterations'] = int(m.group(1))
    else:
        ts = re.findall(r'^Time = (\S+)', s, flags=re.M)
        if ts:
            info['iterations'] = int(float(ts[-1]))
    # CPU time only: the ClockTime printed next to it can jump under WSL
    m = re.findall(r'^ExecutionTime = (\S+) s', s, flags=re.M)
    if m:
        info['cpu_s'] = float(m[-1])
    return info


def no_result_reason(case):
    log = os.path.join(case, SOLVER_LOG)
    if not os.path.isfile(log):
        return 'case not run yet: type  sh Allrun  in this case folder'
    if re.search(r'^End\s*$', read_text(log), flags=re.M):
        return ('no field data saved at endTime (keep endTime a multiple of '
                'writeInterval in system/controlDict)')
    return ('the solver stopped with an error: read the end of its log, '
            'tail -n 30 ' + SOLVER_LOG)


# --------------------------------------------------------------- analysis --
def face_area_centre(p):
    """Area vector (triangle fan) and centre (point average) of a face."""
    x0, y0, z0 = p[0]
    ax = ay = az = 0.0
    for (x1, y1, z1), (x2, y2, z2) in zip(p[1:-1], p[2:]):
        ux, uy, uz = x1 - x0, y1 - y0, z1 - z0
        vx, vy, vz = x2 - x0, y2 - y0, z2 - z0
        ax += 0.5 * (uy * vz - uz * vy)
        ay += 0.5 * (uz * vx - ux * vz)
        az += 0.5 * (ux * vy - uy * vx)
    n = float(len(p))
    return ((ax, ay, az), (sum(q[0] for q in p) / n,
                           sum(q[1] for q in p) / n,
                           sum(q[2] for q in p) / n))


def inlet_conduction(case, latest, pts, C, T, k, patch='inlet'):
    """Heat conducted out of the domain through one patch [W] (> 0: out).

    Same discretisation as the solver for a fixed-temperature patch on an
    orthogonal mesh: k |Sf| (T_cell - T_face) / d."""
    bnd = read_boundary(case)
    if patch not in bnd:
        return NAN
    n, start = bnd[patch]
    owner = read_labels(mesh_file(case, 'owner'))
    faces = read_faces(mesh_file(case, 'faces'), start, n)
    t_face = read_patch_value(os.path.join(latest, 'T'), patch)
    if t_face is None:
        return NAN
    q = 0.0
    for i, f in enumerate(faces):
        cell = owner[start + i]
        (ax, ay, az), (fx, fy, fz) = face_area_centre([pts[j] for j in f])
        area = math.sqrt(ax * ax + ay * ay + az * az)
        cx, cy, cz = C[cell]
        d = abs(ax * (fx - cx) + ay * (fy - cy) + az * (fz - cz)) / area
        tf = t_face[i] if isinstance(t_face, list) else t_face
        q += k * area * (T[cell] - tf) / d
    return q


def analyse(case):
    name = os.path.basename(os.path.abspath(case))
    if not os.path.isdir(case):
        raise CaseError('no such folder')
    if not os.path.isfile(mesh_file(case, 'points')):
        raise CaseError('case not run yet: type  sh Allrun  in this case '
                        'folder')
    times = [t for t in time_dirs(case) if float(t) > 0]
    if not times:
        raise CaseError(no_result_reason(case))
    latest = os.path.join(case, times[-1])
    props = read_props(case)
    pts = read_points(case)
    L = max(p[0] for p in pts) - min(p[0] for p in pts)
    s = max(p[1] for p in pts) - min(p[1] for p in pts)
    depth = max(p[2] for p in pts) - min(p[2] for p in pts)

    q_wall = wall_heat(case)
    mdot = -fo_last(case, 'inletMassFlow', 'sum(phi)')
    t_out = fo_last(case, 'outletBulkT', 'weightedAverage(T)')
    p_in = fo_last(case, 'inletMeanP', 'areaAverage(p)')
    t_in = fo_last(case, 'inletMeanP', 'areaAverage(T)')
    p_out = fo_last(case, 'outletMeanP', 'areaAverage(p)')
    try:
        dp_rgh = (fo_last(case, 'inletMeanP', 'areaAverage(p_rgh)')
                  - fo_last(case, 'outletMeanP', 'areaAverage(p_rgh)'))
    except CaseError:
        dp_rgh = NAN                # older controlDict without p_rgh
    T = read_internal(os.path.join(latest, 'T'))
    t_fin = read_patch_value(os.path.join(latest, 'T'), 'fins')
    if t_fin is None:
        raise CaseError('cannot read the fin temperature from ' + latest)
    if isinstance(t_fin, list):
        t_fin = sum(t_fin) / len(t_fin)

    cp, mu, pr, mw = props['Cp'], props['mu'], props['Pr'], props['molWeight']
    k = mu * cp / pr
    R = RU / mw
    dh = 2.0 * s
    G = mdot / (s * depth)                         # mass flux [kg/(m2 s)]
    rho_in = p_in / (R * t_in)
    u_in = read_patch_value(os.path.join(latest, 'U'), 'inlet')
    u_in = u_in[0] if isinstance(u_in, tuple) else G / rho_in
    re_dh = G * dh / mu
    q_bulk = mdot * cp * (t_out - t_in)
    heated = abs(t_fin - t_in) > 1e-6 and q_wall != 0.0
    dti, dto = t_fin - t_in, t_fin - t_out
    if heated and abs(dti - dto) > 1e-9 and dti * dto > 0:
        lmtd = (dti - dto) / math.log(dti / dto)
        nu = q_wall / (2.0 * L * depth * lmtd) * dh / k
        nu_bulk = q_bulk / (2.0 * L * depth * lmtd) * dh / k
    else:
        nu = nu_bulk = NAN
    try:
        C = read_internal(os.path.join(latest, 'C'))
    except CaseError:
        C = None                    # cellCentres function object removed
    try:
        q_in = (inlet_conduction(case, latest, pts, C, T, k) if C
                else NAN)
    except (CaseError, ValueError, IndexError, ZeroDivisionError):
        q_in = NAN
    info = log_info(case)
    warn = None
    if info['iterations'] and abs(float(times[-1]) - info['iterations']) > 0.5:
        warn = ('fields are from time %s, but the run ended at %d (keep '
                'endTime a multiple of writeInterval)'
                % (times[-1], info['iterations']))
    return {
        'case': name, 'path': case, 'latest': latest, 'warning': warn,
        '_T': T, '_C': C,
        'U_in_m_s': u_in, 'Re_Dh': re_dh,
        'Q_wall_W_per_m': q_wall / depth,
        'Q_bulk_W_per_m': q_bulk / depth,
        'energy_balance_err_pct': 100.0 * (q_wall - q_bulk) / q_wall
        if heated else NAN,
        'Q_in_W_per_m': q_in / depth,
        'closure_pct': 100.0 * (q_wall - q_bulk - q_in) / q_wall
        if heated else NAN,
        'dp_Pa': p_in - p_out,
        'dp_rgh_Pa': dp_rgh,
        'T_out_C': t_out - 273.15,
        'Nu_LMTD': nu, 'Nu_bulk': nu_bulk,
        'mdot_kg_s_per_m': mdot / depth,
        'iterations': info['iterations'],
        'converged': info['converged'],
        'cpu_s': info['cpu_s'],
        'cells': len(T),
        's_mm': s * 1e3, 'L_mm': L * 1e3, 'depth_m': depth,
        'Cp': cp, 'mu': mu, 'Pr': pr, 'MW': mw, 'k': k,
        'T_in_C': t_in - 273.15, 'T_fin_C': t_fin - 273.15,
        'p_out_Pa': p_out,
    }


CSV_COLS = ['case', 'U_in_m_s', 'Re_Dh', 'Q_wall_W_per_m', 'Q_bulk_W_per_m',
            'energy_balance_err_pct', 'Q_in_W_per_m', 'closure_pct', 'dp_Pa',
            'T_out_C', 'Nu_LMTD', 'Nu_bulk', 'mdot_kg_s_per_m', 'iterations',
            'converged', 'cpu_s', 'cells', 's_mm', 'L_mm', 'depth_m', 'Cp',
            'mu', 'Pr', 'MW', 'T_in_C', 'T_fin_C', 'p_out_Pa', 'dp_rgh_Pa']


# ---------------------------------------------------------------- figures --
def plot_libs():
    """(numpy, matplotlib.pyplot) or (None, None) if either is missing."""
    try:
        import numpy
        import matplotlib
        matplotlib.use('Agg')
        import matplotlib.pyplot
    except ImportError:
        return None, None
    return numpy, matplotlib.pyplot


def _style(ax):
    ax.grid(True, color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)
    for side in ('top', 'right'):
        ax.spines[side].set_visible(False)
    for side in ('left', 'bottom'):
        ax.spines[side].set_color(AXIS)
    ax.tick_params(colors=INK2, labelsize=9)
    ax.xaxis.label.set_color(INK2)
    ax.yaxis.label.set_color(INK2)
    ax.title.set_color(INK)


def structured_shape(np, x, y, tol):
    """(nx, ny) if the cells form a blockMesh grid (i fastest), else None."""
    n = len(x)
    nx = 1
    while nx < n and abs(y[nx] - y[0]) < tol:
        nx += 1
    if nx < 2 or n % nx:
        return None
    ny = n // nx
    X, Y = x.reshape(ny, nx), y.reshape(ny, nx)
    if (np.all(np.diff(X[0]) > 0) and np.all(np.diff(Y[:, 0]) > 0)
            and np.all(np.abs(X - X[:1, :]) < tol)
            and np.all(np.abs(Y - Y[:, :1]) < tol)):
        return nx, ny
    return None


def field_figure(r, outdir, yscale, np, plt):
    latest = r['latest']
    if r['_C'] is None:
        raise CaseError('no cell centres C in ' + latest)
    C = np.array(r['_C'])
    T = np.array(r['_T'])
    U = np.array(read_internal(os.path.join(latest, 'U')))
    p = np.array(read_internal(os.path.join(latest, 'p')))
    s, L = r['s_mm'] * 1e-3, r['L_mm'] * 1e-3
    x, y = C[:, 0], C[:, 1]
    shape = structured_shape(np, x, y, 1e-6 * s)
    tin, tfin = r['T_in_C'], r['T_fin_C']
    Tc = T - 273.15

    fig = plt.figure(figsize=(10, 7.4), dpi=130)
    gs = fig.add_gridspec(3, 2, width_ratios=[40, 1],
                          height_ratios=[1.15, 1, 1], hspace=0.55,
                          wspace=0.03)
    ax0 = fig.add_subplot(gs[0, 0])
    cax = fig.add_subplot(gs[0, 1])
    lo, hi = min(tin, tfin), max(tin, tfin)
    iso = hi - lo < 1e-2                  # fins at the inlet temperature
    if iso:
        lo, hi = lo - 0.5, hi + 0.5
    pad = 1e-3 * (hi - lo)                # so that T = Tin itself is filled
    levels = np.linspace(lo - pad, hi + pad, 31)
    if shape:
        nx, ny = shape
        X = x.reshape(ny, nx)[0] * 1e3
        Y = y.reshape(ny, nx)[:, 0] * 1e3
        Z = Tc.reshape(ny, nx)
        # add the boundary values so the colour reaches the fins and inlet
        Xb = np.concatenate([[0.0], X, [L * 1e3]])
        Yb = np.concatenate([[0.0], Y, [s * 1e3]])
        Zb = np.empty((ny + 2, nx + 2))
        Zb[1:-1, 1:-1] = Z
        Zb[1:-1, 0] = tin
        Zb[1:-1, -1] = Z[:, -1]
        Zb[0, :] = tfin
        Zb[-1, :] = tfin
        cf = ax0.contourf(Xb, Yb, Zb, levels=levels, cmap='YlOrRd')
        ax0.contour(Xb, Yb, Zb, levels=levels[::5], colors='white',
                    linewidths=0.5, alpha=0.7)
    else:
        cf = ax0.tricontourf(x * 1e3, y * 1e3, Tc, levels=levels,
                             cmap='YlOrRd')
    ax0.set_aspect(yscale)
    ax0.set_xlim(0, L * 1e3)
    ax0.set_ylim(0, s * 1e3)
    ax0.set_xlabel('x along the flow [mm]')
    ax0.set_ylabel('y [mm]')
    ax0.set_title('(a) Air temperature in one passage, U = %.2g m/s  '
                  '(y axis stretched x%g)' % (r['U_in_m_s'], yscale),
                  loc='left', fontsize=10)
    for side in ('top', 'right', 'left', 'bottom'):
        ax0.spines[side].set_color(AXIS)
    ax0.tick_params(colors=INK2, labelsize=9)
    ax0.xaxis.label.set_color(INK2)
    ax0.yaxis.label.set_color(INK2)
    cb = fig.colorbar(cf, cax=cax)
    cb.set_label('T [\u00b0C]', color=INK2)
    cb.set_ticks(np.linspace(lo, hi, 7))
    cb.set_ticklabels(['%.4g' % v for v in np.linspace(lo, hi, 7)])
    cb.ax.tick_params(colors=INK2, labelsize=8)

    if not shape:
        fig.savefig(os.path.join(outdir, r['case'] + '_field.png'),
                    bbox_inches='tight')
        plt.close(fig)
        return

    # bulk temperature and local Nusselt number along the fins
    R = RU / r['MW']
    rho = p.reshape(ny, nx) / (R * T.reshape(ny, nx))
    ux = U[:, 0].reshape(ny, nx)
    yf = [0.0]
    for yc in Y * 1e-3:
        yf.append(2.0 * yc - yf[-1])
    dy = np.diff(yf)[:, None]
    tb = (rho * ux * Z * dy).sum(0) / (rho * ux * dy).sum(0)
    k = r['k']
    y0, y1 = Y[0] * 1e-3, s - Y[-1] * 1e-3
    q_bot = k * (tfin - Z[0]) / y0                  # W/m2, bottom fin
    q_top = k * (tfin - Z[-1]) / y1                 # W/m2, top fin
    qw = 0.5 * (q_bot + q_top)
    with np.errstate(divide='ignore', invalid='ignore'):
        nu_x = qw * 2.0 * s / (k * (tfin - tb))
    xf = [0.0]
    for xc in X * 1e-3:
        xf.append(2.0 * xc - xf[-1])
    dx = np.diff(xf)
    r['Q_wall_from_T_W_per_m'] = float(((q_bot + q_top) * dx).sum())
    r['_nu_x'] = nu_x

    ax1 = fig.add_subplot(gs[1, 0])
    _style(ax1)
    ax1.plot(X, tb, color=C_CFD, linewidth=2, label='bulk (mixing-cup) T')
    ax1.axhline(tfin, color=C_REF1, linewidth=1.5, linestyle='--',
                label='fin surface')
    ax1.axhline(tin, color=C_REF2, linewidth=1.5, linestyle=':',
                label='inlet air')
    ax1.set_xlim(0, L * 1e3)
    ax1.set_ylim(min(tin, tfin) - 2, max(tin, tfin) + 2)
    ax1.set_xlabel('x [mm]')
    ax1.set_ylabel('T [\u00b0C]')
    ax1.set_title('(b) Air heats up along the passage: outlet bulk '
                  '%.2f \u00b0C' % r['T_out_C'], loc='left', fontsize=10)
    ax1.legend(loc='lower right', fontsize=8, frameon=False)

    ax2 = fig.add_subplot(gs[2, 0])
    _style(ax2)
    if iso:
        ax2.text(0.5, 0.5, 'Fins at the inlet air temperature: no heat '
                 'transfer, so no Nusselt number', transform=ax2.transAxes,
                 ha='center', va='center', color=INK2, fontsize=10)
        ax2.set_xlim(0, L * 1e3)
        ax2.set_title('(c) Local Nusselt number on the fins', loc='left',
                      fontsize=10)
        fig.savefig(os.path.join(outdir, r['case'] + '_field.png'),
                    bbox_inches='tight')
        plt.close(fig)
        return
    ax2.plot(X, nu_x, color=C_CFD, linewidth=2, label='local Nu$_x$ (CFD)')
    # the line is the table's Nu_LMTD (from Q_wall); the mean Nu from Q_bulk
    # (compared with Edwards by hand_calc.py) is named too
    mean_lab = 'mean Nu (LMTD) from Q_wall = %.2f' % r['Nu_LMTD']
    if not math.isnan(r['Nu_bulk']):
        mean_lab += ' (from Q_bulk %.2f)' % r['Nu_bulk']
    ax2.axhline(r['Nu_LMTD'], color=C_REF1, linewidth=1.5, linestyle='--',
                label=mean_lab)
    ax2.axhline(7.54, color=C_REF2, linewidth=1.5, linestyle=':',
                label='fully developed 7.54')
    ax2.set_xlim(0, L * 1e3)
    top = 4.0 * max(7.54, r['Nu_LMTD'])
    ax2.set_ylim(0, top)
    if nu_x[0] > top:
        # the value at the inlet corner grows as the mesh is refined
        ax2.annotate('first cell: %.0f (mesh-dependent)' % nu_x[0],
                     xy=(X[0], top), xytext=(X[0] + 2, top * 0.82),
                     fontsize=8, color=INK2,
                     arrowprops=dict(arrowstyle='->', color=INK2, lw=0.8))
    ax2.set_xlabel('x [mm]')
    ax2.set_ylabel('Nu$_x$ = h$_x$ D$_h$/k')
    ax2.set_title('(c) Local Nusselt number on the fins (D$_h$ = 2s = '
                  '%.3g mm)' % (2 * r['s_mm']), loc='left', fontsize=10)
    ax2.legend(loc='upper right', fontsize=8, frameon=False)

    fig.savefig(os.path.join(outdir, r['case'] + '_field.png'),
                bbox_inches='tight')
    plt.close(fig)


def residual_figure(r, outdir, np, plt):
    try:
        header, rows = read_dat(fo_file(r['path'], 'solverInfo'))
    except CaseError:
        return
    it = np.array([float(row[0]) for row in rows])
    fig, ax = plt.subplots(figsize=(7, 3.6), dpi=130)
    _style(ax)
    series = [('Ux_initial', 'Ux', C_CFD, '-'),
              ('Uy_initial', 'Uy', C_REF1, '--'),
              ('h_initial', 'h (energy)', C_REF2, '-.'),
              ('p_rgh_initial', 'p_rgh', C_REF3, ':')]
    for col, lab, color, ls in series:
        if col in header:
            j = header.index(col)
            v = np.array([float(row[j]) for row in rows])
            ax.semilogy(it, v, color=color, linestyle=ls, linewidth=1.8,
                        label=lab)
    ax.set_xlabel('SIMPLE iteration')
    ax.set_ylabel('initial residual')
    status = ('converged in %d iterations' % r['iterations']
              if r['converged'] else 'NOT converged')
    ax.set_title('Residuals, %s: %s' % (r['case'], status), loc='left',
                 fontsize=10)
    ax.legend(fontsize=8, frameon=False, ncol=4, loc='upper right')
    fig.savefig(os.path.join(outdir, r['case'] + '_residuals.png'),
                bbox_inches='tight')
    plt.close(fig)


def parametric_figure(results, outdir, np, plt):
    sys.path.insert(0, HERE)
    sys.dont_write_bytecode = True        # keep scripts/ free of __pycache__
    try:
        import hand_calc
    except ImportError:
        hand_calc = None
    res = sorted(results, key=lambda r: r['U_in_m_s'])
    u = np.array([r['U_in_m_s'] for r in res])
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(10, 4.0), dpi=130)
    for ax in (a1, a2):
        _style(ax)
    if hand_calc is not None:
        d = hand_calc.props_from_row({kk: str(vv) for kk, vv in
                                      res[0].items()})
        ug = np.linspace(0.8 * u.min(), 1.1 * u.max(), 60)
        hh = [hand_calc.hand(v, d) for v in ug]
        a1.plot(ug, [h['Q_edw'] for h in hh], color=C_REF1, linestyle='--',
                linewidth=1.5, label='hand: thermal entry (Edwards)')
        a1.plot(ug, [h['Q_fd'] for h in hh], color=C_REF2, linestyle=':',
                linewidth=1.5, label='hand: Nu = 7.54 (lower bound)')
        a2.plot(ug, [h['dp_heated'] for h in hh], color=C_REF1,
                linewidth=1.5, label='hand: developing + heating est.')
        a2.plot(ug, [h['dp_dev'] for h in hh], color=C_REF1, linestyle='--',
                linewidth=1.5, label='hand: developing (isothermal)')
        a2.plot(ug, [h['dp_fd'] for h in hh], color=C_REF2, linestyle=':',
                linewidth=1.5, label='hand: fully developed only')
    # CFD points are Q_wall (the table's heat rate). The hand curves are
    # bulk values, so the legend states how far Q_bulk is from Q_wall.
    eb = [r['energy_balance_err_pct'] for r in res
          if not math.isnan(r['energy_balance_err_pct'])]
    cfd_lab = 'CFD (Q_wall)'
    if eb:
        lo, hi = min(abs(v) for v in eb), max(abs(v) for v in eb)
        span = ('%.1f' % lo if '%.1f' % lo == '%.1f' % hi
                else '%.1f-%.1f' % (lo, hi))
        if all(v > 0 for v in eb):
            cfd_lab = 'CFD Q_wall (Q_bulk is %s %% smaller)' % span
        else:
            cfd_lab = 'CFD Q_wall (Q_bulk differs by %s %%)' % span
    a1.plot(u, [r['Q_wall_W_per_m'] for r in res], color=C_CFD,
            linewidth=1.2, marker='o', markersize=8, markeredgecolor='white',
            markeredgewidth=1.5, label=cfd_lab)
    a2.plot(u, [r['dp_Pa'] for r in res], color=C_CFD, linewidth=1.2,
            marker='o', markersize=8, markeredgecolor='white',
            markeredgewidth=1.5, label='CFD')
    for r in (res[0], res[-1]):
        a1.annotate('%.1f' % r['Q_wall_W_per_m'],
                    (r['U_in_m_s'], r['Q_wall_W_per_m']),
                    textcoords='offset points', xytext=(0, 9), ha='center',
                    fontsize=8, color=INK)
        a2.annotate('%.2f' % r['dp_Pa'], (r['U_in_m_s'], r['dp_Pa']),
                    textcoords='offset points', xytext=(0, 9), ha='center',
                    fontsize=8, color=INK)
    a1.set_xlabel('inlet air velocity U [m/s]')
    a1.set_ylabel('heat rate [W per m of fin height]')
    a1.set_title('(a) Heat to the air, one passage', loc='left', fontsize=10)
    a2.set_xlabel('inlet air velocity U [m/s]')
    a2.set_ylabel('pressure drop [Pa]')
    a2.set_title('(b) Air-side pressure drop, L = %.3g mm'
                 % res[0]['L_mm'], loc='left', fontsize=10)
    a1.set_ylim(bottom=0)
    a2.set_ylim(bottom=0)
    a1.legend(fontsize=8, frameon=False, loc='lower right')
    a2.legend(fontsize=8, frameon=False, loc='upper left')
    fig.tight_layout()
    fig.savefig(os.path.join(outdir, 'parametric.png'), bbox_inches='tight')
    plt.close(fig)


# ------------------------------------------------------------------- main --
def fmt(v, f):
    if v is None or (isinstance(v, float) and math.isnan(v)):
        return '-'
    return f % v


def print_table(results):
    w = max(4, min(16, max(len(r['case']) for r in results)))
    head = '%-*s %6s %5s %6s %8s %8s %6s %6s %7s %6s %7s %7s %5s %4s %5s'
    print('Results per 1 m of fin height (2D passage, depth %.3g m)'
          % results[0]['depth_m'])
    print(head % (w, 'case', 'cells', 'U', 'Re_Dh', 'Q_wall', 'Q_bulk',
                  'EB_err', 'Q_in', 'closure', 'dp', 'T_out', 'Nu_LMTD',
                  'iter', 'conv', 'cpu'))
    print(head % (w, '', '', '[m/s]', '[-]', '[W/m]', '[W/m]', '[%]',
                  '[W/m]', '[%]', '[Pa]', '[C]', '[-]', '', '', '[s]'))
    for r in results:
        print(head % (w, r['case'][:w], r['cells'],
                      '%.2f' % r['U_in_m_s'], '%.0f' % r['Re_Dh'],
                      '%.3f' % r['Q_wall_W_per_m'],
                      '%.3f' % r['Q_bulk_W_per_m'],
                      fmt(r['energy_balance_err_pct'], '%.3f'),
                      fmt(r['Q_in_W_per_m'], '%.3f'),
                      fmt(r['closure_pct'], '%.3f'),
                      '%.3f' % r['dp_Pa'], '%.3f' % r['T_out_C'],
                      fmt(r['Nu_LMTD'], '%.3f'), fmt(r['iterations'], '%d'),
                      'yes' if r['converged'] else 'NO',
                      fmt(r['cpu_s'], '%.1f')))
    print('Q_bulk = mdot*cp*(T_out - T_in); EB_err = (Q_wall - Q_bulk)/Q_wall')
    print('Q_in = heat conducted back out through the inlet face; '
          'closure = (Q_wall - Q_bulk - Q_in)/Q_wall')
    print('dp = p_in - p_out (area averages); cpu = solver ExecutionTime')
    # p_rgh = p - rho*g*h differs from p only when gravity is switched on
    grav = [r for r in results if not math.isnan(r['dp_rgh_Pa'])
            and abs(r['dp_Pa'] - r['dp_rgh_Pa']) > 1e-3]
    if grav:
        print('Gravity is on (constant/g), so dp includes the hydrostatic '
              'pressure difference.\ndp_rgh = p_rgh_in - p_rgh_out leaves '
              'it out (p_rgh = p - rho*g*h):')
        for r in grav:
            print('  %s: dp = %.3f Pa, dp_rgh = %.3f Pa'
                  % (r['case'], r['dp_Pa'], r['dp_rgh_Pa']))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('cases', nargs='+', help='case folders')
    ap.add_argument('-o', '--out', default='results',
                    help='output folder (default: ./results)')
    ap.add_argument('--no-plots', action='store_true')
    ap.add_argument('--yscale', type=float, default=5.0,
                    help='y stretch factor of the field plot (default 5)')
    a = ap.parse_args(argv)
    np = plt = None
    if not a.no_plots:
        np, plt = plot_libs()
        if np is None:
            print('[post.py] Figures skipped: numpy or matplotlib is '
                  'missing.\n          The table and summary.csv do not '
                  'need them. For the figures type:\n          ' + INSTALL,
                  file=sys.stderr)

    results, failed = [], 0
    for case in a.cases:
        try:
            r = analyse(case)
        except (CaseError, OSError, ValueError, IndexError) as e:
            failed += 1
            print('[post.py] %s: %s' % (case, e), file=sys.stderr)
            continue
        results.append(r)
        if r['warning']:
            print('[post.py] %s: WARNING: %s' % (case, r['warning']),
                  file=sys.stderr)
        os.makedirs(a.out, exist_ok=True)
        if np is not None:
            try:
                field_figure(r, a.out, a.yscale, np, plt)
                residual_figure(r, a.out, np, plt)
            except (CaseError, OSError, ValueError, IndexError) as e:
                print('[post.py] %s: figure skipped: %s' % (case, e),
                      file=sys.stderr)
    if not results:
        return 1

    print_table(results)
    with open(os.path.join(a.out, 'summary.csv'), 'w', newline='') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(CSV_COLS)
        for r in results:
            w.writerow([r.get(c, '') if not isinstance(r.get(c), float)
                        else '%.6g' % r[c] for c in CSV_COLS])
    # Q and dp versus U only when the cases differ in inlet velocity
    if np is not None and len({round(r['U_in_m_s'], 6) for r in results}) > 1:
        parametric_figure(results, a.out, np, plt)
    print('Wrote %s/summary.csv%s' % (a.out, ' (no figures)' if np is None
                                      else ' and PNG figures'))
    return 1 if failed else 0


if __name__ == '__main__':
    sys.exit(main())
