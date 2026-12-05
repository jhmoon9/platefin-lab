#!/usr/bin/env python3
"""Hand calculations for laminar air flow between two isothermal parallel fins.

Usage
    python3 hand_calc.py                          # U = 1, 2, 3 m/s
    python3 hand_calc.py --U 1.5 2.5              # other inlet velocities
    python3 hand_calc.py --csv results/summary.csv   # compare with CFD

With --csv the geometry, air data and velocities are taken from the CSV
written by post.py, so the hand calculation uses exactly the CFD inputs.
All heat rates are per 1 m of fin height [W/m].
Only the Python standard library is needed, so this script also runs in
Windows or macOS Python (python instead of python3 on Windows).

Checks
 1. Energy balance.  Q = mdot*cp*(Tout - Tin) must equal the heat Q_wall that
    leaves the fins (CFD).  For a mean Nusselt number Nu_m the outlet
    temperature follows from
        (Tw - Tout)/(Tw - Tin) = exp(-4 x* Nu_m),   x* = L/(Dh Re Pr).
    Nu_m defined this way is the LMTD Nusselt number computed from Q_bulk
    (the bulk temperature rise).  The CFD value compared with the
    correlations below is therefore Nu_b (from Q_bulk), not Nu_w (from
    Q_wall, which also contains the heat conducted out of the inlet face).
 2. Heat transfer, Dh = 2 s (twice the fin gap), properties constant:
    a) fully developed laminar flow, isothermal plates: Nu = 7.54
       (Incropera et al., Fundamentals of Heat and Mass Transfer, 7th ed.,
       Table 8.1; Cengel and Ghajar, Heat and Mass Transfer, 6th ed.,
       Table 8-1).  The mean Nu of a heated passage cannot be lower.
    b) thermal entrance region of isothermal parallel plates, Edwards et al.
       (1979), i.e. D. K. Edwards, V. E. Denny and A. F. Mills, Transfer
       Processes, 2nd ed., Hemisphere, 1979 (reference 10 of Chapter 8 in
       Cengel and Ghajar), as printed in Cengel and Ghajar, 6th ed.,
       Eq. (8-64), p. 511:
           Nu = 7.54 + 0.03 (Dh/L) Re Pr / (1 + 0.016 [(Dh/L) Re Pr]^(2/3))
       valid for Re <= 2800.  Cengel states the assumption "hydrodynamically
       developed when the fluid enters" only for the circular-tube form,
       Eq. (8-62); Eq. (8-64) is read here the same way.  Air (Pr = 0.71)
       that enters with a flat profile (simultaneously developing flow)
       transfers somewhat more heat, so the CFD value is expected a few
       percent ABOVE this line.
 3. Pressure drop, isothermal, x+ = L/(Dh Re), dp = DP* * rho U^2/2:
    a) fully developed:  DP* = 96 x+   (Darcy f Re = 96, same tables)
    b) developing flow: the form of Shah (1978), ASME J. Fluids Eng. 100(2),
       177-179, doi:10.1115/1.3448626 (see also Shah and London 1978,
       pp. 40-42 and 168), with the parallel-plate constants 0.674 and
       2.9e-5 as quoted in the MIT 2.006 course notes (2009), Eq. (9.115):
           DP* = 4 x+ [ 3.44/sqrt(x+)
                        + (24 + 0.674/(4 x+) - 3.44/sqrt(x+))
                          / (1 + 2.9e-5 (x+)^-2) ]
    c) heating estimate (a 1-D engineering estimate, not from a source):
           dp_heated = dp_dev * Tb_mean/Tin + G^2 (1/rho_out - 1/rho_in)
       friction grows with the mean velocity of the expanding air, and the
       second term is the momentum needed to accelerate it.
"""

import argparse
import csv
import math
import os
import sys

RU = 8314.46261815324   # universal gas constant [J/(kmol K)] (OpenFOAM value)
NAN = float('nan')

DEFAULTS = {
    's': 0.002,      # fin gap [m]
    'L': 0.05,       # flow length [m]
    'Cp': 1005.0,    # [J/(kg K)]
    'mu': 1.85e-5,   # [Pa s]
    'Pr': 0.71,
    'MW': 28.96,     # [kg/kmol]
    'p': 1.0e5,      # outlet pressure [Pa]
    'Tin': 293.15,   # inlet air [K]
    'Tw': 323.15,    # fin surface [K]
}


def nu_edwards(gz):
    """Mean Nu, thermal entrance, isothermal parallel plates (Cengel 8-64)."""
    return 7.54 + 0.03 * gz / (1.0 + 0.016 * gz ** (2.0 / 3.0))


def dpstar_fd(xp):
    """Dimensionless pressure drop, fully developed (Darcy f Re = 96)."""
    return 96.0 * xp


def dpstar_shah(xp):
    """Dimensionless apparent pressure drop, Shah (1978) form."""
    a = 3.44 / math.sqrt(xp)
    return 4.0 * xp * (a + (24.0 + 0.674 / (4.0 * xp) - a)
                       / (1.0 + 2.9e-5 / xp ** 2))


def hand(U, d=None):
    """All hand-calculated quantities for inlet velocity U [m/s]."""
    d = dict(DEFAULTS, **(d or {}))
    R = RU / d['MW']
    k = d['mu'] * d['Cp'] / d['Pr']
    s, L = d['s'], d['L']
    Dh = 2.0 * s
    rho_in = d['p'] / (R * d['Tin'])
    G = rho_in * U                    # mass flux [kg/(m2 s)]
    mdot = G * s                      # [kg/(s m)] per 1 m of fin height
    Re = G * Dh / d['mu']
    gz = Dh / L * Re * d['Pr']        # (Dh/L) Re Pr = 1/x*
    xs = 1.0 / gz
    out = {'U': U, 'Re': Re, 'xstar': xs, 'mdot': mdot, 'k': k}
    for tag, nu in (('fd', 7.54), ('edw', nu_edwards(gz))):
        theta = math.exp(-4.0 * xs * nu)
        tout = d['Tw'] - (d['Tw'] - d['Tin']) * theta
        out['Nu_' + tag] = nu
        out['Tout_' + tag] = tout
        out['Q_' + tag] = mdot * d['Cp'] * (tout - d['Tin'])
    xp = L / (Dh * Re)
    q = 0.5 * rho_in * U * U
    out['xplus'] = xp
    out['dp_fd'] = dpstar_fd(xp) * q
    out['dp_dev'] = dpstar_shah(xp) * q
    ntu = 4.0 * xs * out['Nu_edw']
    tb_mean = d['Tw'] - (d['Tw'] - d['Tin']) * (1.0 - math.exp(-ntu)) / ntu
    rho_out = d['p'] / (R * out['Tout_edw'])
    out['dp_heated'] = (out['dp_dev'] * tb_mean / d['Tin']
                        + G * G * (1.0 / rho_out - 1.0 / rho_in))
    return out


def props_from_row(row):
    """Case data stored by post.py in summary.csv."""
    return {
        's': float(row['s_mm']) * 1e-3,
        'L': float(row['L_mm']) * 1e-3,
        'Cp': float(row['Cp']),
        'mu': float(row['mu']),
        'Pr': float(row['Pr']),
        'MW': float(row['MW']),
        'p': float(row['p_out_Pa']),
        'Tin': float(row['T_in_C']) + 273.15,
        'Tw': float(row['T_fin_C']) + 273.15,
    }


def nu_bulk(row, d, h):
    """Mean Nu from the outlet bulk temperature (Q_bulk), as in check 1."""
    if row.get('Nu_bulk', '') not in ('', None):
        return float(row['Nu_bulk'])
    tout = float(row['T_out_C']) + 273.15          # older summary.csv files
    if d['Tw'] == d['Tin']:
        return NAN
    theta = (d['Tw'] - tout) / (d['Tw'] - d['Tin'])
    return math.log(1.0 / theta) / (4.0 * h['xstar']) if 0 < theta < 1 else NAN


def pct(a, b):
    return 100.0 * (a - b) / b if b and not math.isnan(b) else NAN


def num(v, f):
    """Formatted number, or '-' for NaN."""
    return '-' if v is None or math.isnan(v) else f % v


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--U', type=float, nargs='+', default=[1.0, 2.0, 3.0],
                    help='inlet velocities [m/s] (ignored with --csv)')
    ap.add_argument('--csv', help='summary.csv written by post.py')
    a = ap.parse_args(argv)

    rows = []
    if a.csv:
        if not os.path.isfile(a.csv):
            sys.exit('summary.csv not found: %s\n'
                     'Run  sh Allrun  in the case folder first (it writes '
                     'results/summary.csv),\nor use the reference results: '
                     '--csv results_reference/summary_sweep.csv' % a.csv)
        with open(a.csv, newline='') as f:
            rows = list(csv.DictReader(f))
        if not rows:
            sys.exit('no rows in ' + a.csv)
        cases = [(r['case'], float(r['U_in_m_s']), props_from_row(r), r)
                 for r in rows]
    else:
        cases = [('U=%g' % u, u, dict(DEFAULTS), None) for u in a.U]

    d0 = cases[0][2]
    print('Hand calculation: s = %.3g mm, L = %.3g mm, Dh = 2s, air Cp = %g, '
          'mu = %.3g, Pr = %g, Tin = %.2f C, Tfin = %.2f C'
          % (d0['s'] * 1e3, d0['L'] * 1e3, d0['Cp'], d0['mu'], d0['Pr'],
             d0['Tin'] - 273.15, d0['Tw'] - 273.15))
    if any(c[2] != d0 for c in cases[1:]):
        print('The cases differ in geometry, air data or temperatures: each '
              'row uses its own\nvalues (the line above shows the first '
              'case).')
    print('Heat rates in W per 1 m of fin height.\n')

    # width of the case column: the longest name, 10 to 16 characters
    w = max(10, min(16, max(len(c[0]) for c in cases)))
    print('%-*s %5s %6s %8s | %6s %7s %7s | %7s %7s | %6s %6s %6s'
          % (w, 'case', 'U', 'Re', 'x*', 'Nu_fd', 'Nu_Edw', 'Tout_E',
             'Q_7.54', 'Q_Edw', 'dp_fd', 'dp_dev', 'dp_hot'))
    hres = []
    for name, u, d, _ in cases:
        h = hand(u, d)
        hres.append(h)
        print('%-*s %5.2f %6.0f %8.4f | %6.2f %7.3f %7.2f | %7.2f %7.2f |'
              ' %6.2f %6.2f %6.2f'
              % (w, name[:w], u, h['Re'], h['xstar'], h['Nu_fd'], h['Nu_edw'],
                 h['Tout_edw'] - 273.15, h['Q_fd'], h['Q_edw'],
                 h['dp_fd'], h['dp_dev'], h['dp_heated']))
    print('  Nu_fd = 7.54 (fully developed), Nu_Edw = Eq. (8-64), '
          'dp_dev = Shah and London, dp_hot = dp_dev + heating estimate')

    if not a.csv:
        return 0

    print('\nCFD versus hand calculation (difference in % of the hand value)')
    line = '%-*s %7s %7s %5s | %5s %5s %7s %6s | %6s %6s | %6s %6s %6s'
    print(line % (w, 'case', 'Q_wall', 'Q_bulk', 'EB%', 'Nu_w', 'Nu_b',
                  '>=7.54?', 'vsEdw', 'QvsEdw', 'dTout', 'dp_CFD', 'vsDev',
                  'vsHot'))
    for (name, u, d, r), h in zip(cases, hres):
        qb = float(r['Q_bulk_W_per_m'])
        nb = nu_bulk(r, d, h)
        dp = float(r['dp_Pa'])
        tout = float(r['T_out_C']) + 273.15
        print(line % (w, name[:w], '%.2f' % float(r['Q_wall_W_per_m']),
                      '%.2f' % qb,
                      num(float(r['energy_balance_err_pct']), '%.2f'),
                      num(float(r['Nu_LMTD']), '%.2f'), num(nb, '%.2f'),
                      '-' if math.isnan(nb) else
                      ('yes' if nb >= 7.54 else 'NO'),
                      num(pct(nb, h['Nu_edw']), '%+.1f'),
                      num(pct(qb, h['Q_edw']), '%+.1f'),
                      '%+.2f' % (tout - h['Tout_edw']), '%.2f' % dp,
                      num(pct(dp, h['dp_dev']), '%+.1f'),
                      num(pct(dp, h['dp_heated']), '%+.1f')))
    print('  Nu_w = Nu_LMTD of the Allrun table (from Q_wall). Nu_b = the '
          'same from Q_bulk,\n  i.e. from the outlet bulk temperature, the '
          'definition used by Edwards: vsEdw uses Nu_b.')
    print('  EB% = (Q_wall - Q_bulk)/Q_wall; QvsEdw compares Q_bulk; '
          'dTout = T_out(CFD) - T_out(Edwards) [K].')
    print('  Expected: Nu_b >= 7.54 and a few % above Edwards (flat inlet '
          'profile); dp_CFD above\n  dp_dev because the air is heated '
          '(expands) and the inlet corner adds a pressure peak.')
    return 0


if __name__ == '__main__':
    sys.exit(main())
