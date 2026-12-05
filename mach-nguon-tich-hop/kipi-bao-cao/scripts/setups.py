"""Thiết lập KiPI (PISetup dạng dict) cho board mach-nguon-tich-hop @ 471732e.

Kịch bản:
  A  = chạy pin 3S 11,1 V, tải USB-C J4 5 V / 3 A (đỉnh), không adapter.
  B  = adapter PD 20 V: sạc CC 1,54 A (CV 12,6 V) + tải J4 5 V / 3 A qua D5.
mode "dc": VRM buck đặt ở chân switch (để lưới đồng của nút SW được giải dòng trung bình).
mode "ac": VRM buck đặt ở đầu ra cuộn cảm (đúng cho trở kháng PDN và Coupled Noise).
"""

# ---- thông số linh kiện (datasheet điển hình) ----
R_F1 = 0.025      # cầu chì 1812 5 A
R_AO4459 = 0.050  # Q2, Q3 Rds(on) @ |Vgs| 10 V
R_AO4406 = 0.012  # Q7, Q8
R_R37 = 0.020     # Rsense BMS
R_R15 = 0.130     # Rcs CN3703
DCR_L1 = 0.060    # 33 uH 12x12
DCR_L2 = 0.045    # 47 uH 3,5 A 12x12
DCR_L3 = 0.018    # SRN6045TA-2R2M
VF_SS34 = 0.40

I_LOAD = 3.0      # J4, đỉnh
I_CHG = 1.54      # CN3703 CC
V_BAT = 11.1
EFF_LM_BAT = 0.85
EFF_LM_USB = 0.80
EFF_CN = 0.90


def pin(ref, net, *pins):
    return {"ref": ref, "net": net, "pins": list(pins)}


G_U5 = pin("U5", "GND", "3", "5")
G_J4 = pin("J4", "GND", "A12", "B12", "SH")
G_J1 = pin("J1", "GND", "A1", "A12", "B1", "B12", "SH")
G_U4 = pin("U4", "GND", "2", "3", "7", "10")
G_U2 = pin("U2", "GND", "2")
G_U3 = pin("U3", "GND", "7", "8")


def link(name, a, b, r, esl=None, vf=None):
    d = {"name": name, "side_a": a, "side_b": b, "resistance": r}
    if esl:
        d["esl_h"] = esl
    if vf:
        d["diode_vf"] = vf
    return d


def load(name, sup, i, gnd, tol=5.0):
    return {"name": name, "supply": sup, "current": i, "ground": gnd,
            "tol_min": -tol, "tol_max": tol, "tol_pct": True}


BMS_LINKS = [
    link("R37_Rsense", pin("R37", "/B-", "1"), pin("R37", "/BMS_N", "2"), R_R37),
    link("Q7_DO", pin("Q7", "/BMS_N", "1", "2", "3"), pin("Q7", "/BMS_MID", "5", "6", "7", "8"), R_AO4406),
    link("Q8_CO", pin("Q8", "/BMS_MID", "5", "6", "7", "8"), pin("Q8", "GND", "1", "2", "3"), R_AO4406),
]

CAPS = [
    {"name": "C18 470uF/35V alu", "capacitance_f": 470e-6, "esl_h": 3e-9, "esr_ohm": 0.08, "refs": ["C18"], "rated_v": 35, "kept_at_rated_pct": 100, "dielectric": ""},
    {"name": "C20 330uF/35V alu", "capacitance_f": 330e-6, "esl_h": 3e-9, "esr_ohm": 0.10, "refs": ["C20"], "rated_v": 35, "kept_at_rated_pct": 100, "dielectric": ""},
    {"name": "C30 100uF/10V polymer", "capacitance_f": 100e-6, "esl_h": 1.5e-9, "esr_ohm": 0.05, "refs": ["C30"], "rated_v": 10, "kept_at_rated_pct": 100, "dielectric": ""},
    {"name": "22uF/10V X5R 0805", "capacitance_f": 22e-6, "esl_h": 0.6e-9, "esr_ohm": 0.005, "refs": ["C31"], "rated_v": 10, "kept_at_rated_pct": 40, "dielectric": "X5R"},
    {"name": "10uF/25V X5R 0805", "capacitance_f": 10e-6, "esl_h": 0.6e-9, "esr_ohm": 0.005, "refs": ["C13", "C14"], "rated_v": 25, "kept_at_rated_pct": 40, "dielectric": "X5R"},
    {"name": "10uF/50V X7R 1210", "capacitance_f": 10e-6, "esl_h": 0.8e-9, "esr_ohm": 0.004, "refs": ["C10", "C11"], "rated_v": 50, "kept_at_rated_pct": 50, "dielectric": "X7R"},
    {"name": "1uF/50V X7R 0805", "capacitance_f": 1e-6, "esl_h": 0.6e-9, "esr_ohm": 0.010, "refs": ["C19", "C3", "C6"], "rated_v": 50, "kept_at_rated_pct": 60, "dielectric": "X7R"},
    {"name": "100nF X7R 0805", "capacitance_f": 100e-9, "esl_h": 0.6e-9, "esr_ohm": 0.020, "refs": ["C1", "C2", "C4", "C21", "C32"], "rated_v": 50, "kept_at_rated_pct": 70, "dielectric": "X7R"},
]

PROBE_J4 = {"name": "J4_5V_OUT", "rail": pin("J4", "/+5V_OUT", "A9", "B9"), "ground": pin("J4", "GND", "A12", "B12"),
            "target_ohm": 0.083, "target_hz": 1e6, "step_a": 1.5, "slew_a_per_us": 1.0}
PROBE_U5IN = {"name": "U5_VIN", "rail": pin("U5", "/VSYS", "1"), "ground": G_U5,
              "target_ohm": 0.2, "target_hz": 1e6}
PROBE_U4VCC = {"name": "U4_VCC", "rail": pin("Q2", "+V_USB", "1", "2", "3"), "ground": G_U4,
               "target_ohm": 0.5, "target_hz": 1e6}
PROBE_BAT = {"name": "U4_BAT", "rail": pin("U4", "/P+", "14"), "ground": G_U4,
             "target_ohm": 0.2, "target_hz": 1e6}


def lm2596(mode, eff):
    v = {"name": "LM2596", "kind": "smps", "voltage": 5.0, "efficiency": eff,
         "quiescent_a": 0.005, "input": pin("U5", "/VSYS", "1"), "ground": G_U5,
         "current_limit_a": 3.6, "sense": pin("U5", "+5V", "4")}
    if mode == "dc":
        v["output"] = pin("U5", "/BUCK_SW", "2")
        links = [link("L2_47uH", pin("L2", "/BUCK_SW", "1"), pin("L2", "+5V", "2"), DCR_L2),
                 link("L3_2u2H", pin("L3", "+5V", "1"), pin("L3", "/+5V_OUT", "2"), DCR_L3, esl=2.2e-6)]
    else:
        v["output"] = pin("L2", "+5V", "2")
        links = [link("L3_2u2H", pin("L3", "+5V", "1"), pin("L3", "/+5V_OUT", "2"), DCR_L3, esl=2.2e-6)]
    return v, links


def scenario(name, mode="dc"):
    if name == "A":
        vrms = [{"name": "PIN_3S", "kind": "source", "voltage": V_BAT,
                 "output": pin("J6", "/BAT+", "1"), "ground": pin("J6", "/B-", "2")}]
        lm, lml = lm2596(mode, EFF_LM_BAT)
        vrms.append(lm)
        links = [link("F1_5A", pin("F1", "/BAT+", "1"), pin("F1", "/P+", "2"), R_F1),
                 link("Q3_PPATH", pin("Q3", "/P+", "5", "6", "7", "8"), pin("Q3", "/VSYS", "1", "2", "3"), R_AO4459),
                 *BMS_LINKS, *lml]
        loads = [load("J4_USB_5V", pin("J4", "/+5V_OUT", "A9", "B9"), I_LOAD, G_J4)]
        probes = [PROBE_J4, PROBE_U5IN]
        aggs = [lm_aggressor(mode)]
        victims = VICTIMS_A
    else:
        vrms = [{"name": "USB_PD_20V", "kind": "source", "voltage": 20.0,
                 "output": pin("J1", "+V_USB", "A4", "A9", "B4", "B9"), "ground": G_J1},
                {"name": "LDO_3V3", "kind": "ldo", "voltage": 3.3, "quiescent_a": 0.000001,
                 "input": pin("U2", "+V_USB", "1"), "output": pin("U2", "+3V3", "5"), "ground": G_U2}]
        cn = {"name": "CN3703", "kind": "smps", "voltage": 12.6, "efficiency": EFF_CN,
              "quiescent_a": 0.002, "input": pin("Q2", "+V_USB", "1", "2", "3"), "ground": G_U4,
              "sense": pin("U4", "/P+", "14")}
        if mode == "dc":
            cn["output"] = pin("D3", "/CHG_SW", "1")
            chl = [link("L1_33uH", pin("L1", "/CHG_SW", "1"), pin("L1", "/CHG_CSP", "2"), DCR_L1)]
        else:
            cn["output"] = pin("L1", "/CHG_CSP", "2")
            chl = []
        lm, lml = lm2596(mode, EFF_LM_USB)
        vrms += [cn, lm]
        links = [link("D5_SS34", pin("D5", "+V_USB", "2"), pin("D5", "/VSYS", "1"), 0.03, vf=VF_SS34),
                 *chl,
                 link("R15_Rcs", pin("R15", "/CHG_CSP", "1"), pin("R15", "/P+", "2"), R_R15),
                 link("F1_5A", pin("F1", "/P+", "2"), pin("F1", "/BAT+", "1"), R_F1),
                 *BMS_LINKS, *lml]
        loads = [load("J4_USB_5V", pin("J4", "/+5V_OUT", "A9", "B9"), I_LOAD, G_J4),
                 load("PIN_3S_SAC", pin("J6", "/BAT+", "1"), I_CHG, pin("J6", "/B-", "2")),
                 load("LOGIC_3V3", pin("U3", "+3V3", "16"), 0.005, G_U3)]
        probes = [PROBE_J4, PROBE_U5IN, PROBE_U4VCC, PROBE_BAT]
        aggs = [lm_aggressor(mode), cn_aggressor(mode)]
        victims = VICTIMS_B
    d = {"vrms": vrms, "links": links, "loads": loads, "caps": CAPS, "probes": probes,
         "via_current_limit_a": 1.0,
         "thermal": {"enabled": mode == "dc", "ambient_c": 25.0, "iterations": 3,
                     "component_heat": False, "max_rise_c": 30.0},
         "ac": {"f_start_hz": 1e3, "f_stop_hz": 100e6, "points_per_decade": 60,
                "field_points_per_decade": 10, "dc_bias": True},
         "aggressors": aggs, "victims": victims,
         "noise": {"scan": True, "scan_radius_mm": 10.0, "scan_top_n": 6, "board_model": True}}
    return d


def lm_aggressor(mode):
    return {"name": "LM2596_150k", "vrm": "LM2596", "topology": "buck", "fsw_hz": 150e3,
            "rise_s": 30e-9, "fall_s": 30e-9, "load_a": I_LOAD, "ripple_probes": ["J4_5V_OUT"],
            "phases": [{"inductor": "L2", "inductance_h": 47e-6, "dcr_ohm": DCR_L2,
                        "switch_net": "/BUCK_SW", "high_side": pin("U5", "/VSYS", "1"),
                        "low_side": pin("D6", "GND", "2"), "input_caps": ["C18", "C19"],
                        "output_caps": ["C20", "C21"], "inductor_shielded": False,
                        "coss_f": 400e-12, "qrr_c": 0.0}]}


def cn_aggressor(mode):
    return {"name": "CN3703_300k", "vrm": "CN3703", "topology": "buck", "fsw_hz": 300e3,
            "rise_s": 20e-9, "fall_s": 20e-9, "load_a": I_CHG, "ripple_probes": ["U4_BAT"],
            "phases": [{"inductor": "L1", "inductance_h": 33e-6, "dcr_ohm": DCR_L1,
                        "switch_net": "/CHG_SW", "high_side": pin("Q2", "+V_USB", "1", "2", "3"),
                        "low_side": pin("D4", "GND", "2"), "input_caps": ["C10", "C11"],
                        "output_caps": ["C13", "C14"], "rds_on_hs_ohm": R_AO4459, "coss_f": 300e-12, "qrr_c": 0.0,
                        "inductor_shielded": False}]}


VICTIMS_A = [
    {"net": "/CC1_OUT", "preset": "open_drain", "logic_v": 5.0},
    {"net": "/CC2_OUT", "preset": "open_drain", "logic_v": 5.0},
    {"net": "/BMS_VM", "preset": "analog", "logic_v": 3.3},
    {"net": "/BMS_CO", "preset": "cmos", "logic_v": 12.0},
]
VICTIMS_B = VICTIMS_A + [
    {"net": "/CHG_TEMP", "preset": "analog", "logic_v": 3.3},
    {"net": "/CHG_COM1", "preset": "analog", "logic_v": 3.3},
    {"net": "/CC1", "preset": "open_drain", "logic_v": 3.3},
    {"net": "/PG", "preset": "open_drain", "logic_v": 3.3},
]
