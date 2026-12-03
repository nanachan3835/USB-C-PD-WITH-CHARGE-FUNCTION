# DESIGN – Mạch nguồn tích hợp: USB-C PD 20 V → sạc pin 3S → 5 V sạch ra USB-C

> Cập nhật: 2026-11-29 · Board: `mach-nguon-tich-hop.kicad_sch` / `.kicad_pcb` (KiCad 10.0)
>
> Tài liệu gốc:
> - [DS:CN3703] Consonance CN3703 Rev.1.2
> - [DS:BM3451] BYD WI-D06-J-0036 Rev.A/1
> - [DS:LM2596] TI SNVS124G (03/2023)
> - [DS:TPS709] TI SBVS186H
> - [DS:CH224] WCH CH224 V2.0 (tiếng Trung)
> - Mạch gốc "USB-C Advanced Power Supply" V1.0 (FEDEVEL, CC BY-NC-SA 4.0)
>
> Quy ước: điện áp so với GND hệ thống (= P−) trừ khi ghi khác. Số thập phân dùng dấu phẩy.

---

## Mục lục
1. [Tổng quan và thông số](#1-tổng-quan-và-thông-số)
2. [Sơ đồ khối và các net nguồn](#2-sơ-đồ-khối-và-các-net-nguồn)
3. [Vùng 1 – Đầu vào USB-C PD (CH224Q, mạch gốc)](#3-vùng-1--đầu-vào-usb-c-pd-ch224q-mạch-gốc)
4. [Vùng 2a – Bộ sạc pin 3S (CN3703)](#4-vùng-2a--bộ-sạc-pin-3s-cn3703)
5. [Vùng 2b – Power path](#5-vùng-2b--power-path)
6. [Vùng 4 – Bảo vệ pin 3S (BM3451)](#6-vùng-4--bảo-vệ-pin-3s-bm3451)
7. [Vùng 3 – Hạ áp 5 V (LM2596), lọc LC và USB-C ra](#7-vùng-3--hạ-áp-5-v-lm2596-lọc-lc-và-usb-c-ra)
8. [Phối hợp giữa các khối và quỹ công suất](#8-phối-hợp-giữa-các-khối-và-quỹ-công-suất)
9. [Sơ đồ mass (GND)](#9-sơ-đồ-mass-gnd)
10. [PCB: kích thước, xếp chồng, bố trí, ràng buộc](#10-pcb-kích-thước-xếp-chồng-bố-trí-ràng-buộc)
11. [Lắp ráp, thứ tự cắm và quy trình thử](#11-lắp-ráp-thứ-tự-cắm-và-quy-trình-thử)
12. [Danh sách linh kiện chính](#12-danh-sách-linh-kiện-chính)
13. [Lưu ý, giới hạn và việc còn mở](#13-lưu-ý-giới-hạn-và-việc-còn-mở)

---

## 1. Tổng quan và thông số

Mạch nhận nguồn từ adapter USB-C PD, xin mức **20 V**, rồi:
- **sạc** một khối pin Li-ion **3S** (12,6 V khi đầy) theo đúng quy trình dòng hằng / áp hằng (CC/CV),
- **bảo vệ** pin: quá nạp, quá xả, quá dòng, ngắn mạch, quá nhiệt, cân bằng cell,
- **cấp 5 V sạch** cho board cảm biến AIR_QUALITY_SENSOR qua cổng USB-C, kể cả khi đã rút adapter (chạy bằng pin).

| Thông số | Giá trị |
|---|---|
| Đầu vào | USB-C PD, **20 V** (DIP SW1 gạt 20 V), adapter khuyến nghị ≥ 45 W (20 V / ≥ 2,25 A) |
| Pin | Li-ion 3S: đầy 12,6 V, danh định 11,1 V, ngắt xả 7,5 V |
| Dòng sạc | 1,54 A (CC), nhỏ giọt 0,23 A, ngắt sạc khi dòng xuống 0,14 A |
| Đầu ra | 5 V qua USB-C (J4): 2 A liên tục, 3 A đỉnh, báo mức 1,5 A trên CC |
| Gợn đầu ra | ≈ 50 mV trước tầng lọc → dưới 1 mV sau tầng lọc LC (ước tính) |
| Đầu ra phụ | J2: VBUS thô (theo SW1, tối đa 28 V), giữ từ mạch gốc |
| Board | 50,8 × 104 mm, 4 lớp, 1,6 mm; 4 lỗ M2.5 trùng board cảm biến + 2 lỗ phụ |

---

## 2. Sơ đồ khối và các net nguồn

```
 USB-C J1 ──► CH224Q (U1) ──► +V_USB (20 V) ───────┬──────────────┬──────────────────┐
     (PD, CC1/CC2)    │                            │              │                  │
                      ├─► TPS70933 (U2) ─► +3V3    │              │                  └─► J2 (VBUS thô)
                      │      (logic, LED, CFG)     │              │
                      └─► PG ─► LED lỗi, mux LED   ▼              ▼
                                         CN3703 (U4) sạc     D5 (Schottky)
                                         CC/CV 12,6 V             │
                                              │ P+                ▼
                     J6/J5 ◄─ BAT+ ◄─ F1 5 A ◄┤             VSYS ──► LM2596 (U5) ─► +5V ─► L3 + C30..C32 ─► +5V_OUT ─► USB-C J4
                     (pin 3S)                 └──► Q3 (P-MOS) ─┘        (7,5–19,6 V)     (lọc LC)              (Rp 22 kΩ, TVS D7)
                        │
                        B− ─► R37 Rsense ─► Q7 (DO) ─► Q8 (CO) ─► P− = GND hệ thống
                                 └──────── BM3451 (U6) giám sát cell, điều khiển Q7/Q8, cân bằng
```

| Net | Nguồn cấp | Dải điện áp | Dòng max | Dùng cho |
|---|---|---|---|---|
| +V_USB | VBUS từ J1 qua adapter PD | 5 V (khi chưa thương lượng) → 20 V | ≈ 1,8 A | CH224Q, TPS70933, CN3703, power path, J2 |
| +3V3 | TPS70933 | 3,3 V | ≤ 150 mA (dùng ≈ 5 mA) | Kéo lên CFG, LED lỗi, MC14051 |
| P+ | Đầu ra CN3703 / cực dương pin sau cầu chì | 7,5–12,6 V | 1,54 A sạc; ≈ 1,7 A xả | Pin, power path |
| BAT+ | Cực dương pin (trước F1) | 7,5–12,6 V | 5 A (ngưỡng cầu chì) | F1, chân đo áp của BM3451 |
| B− | Cực âm pin | 0 V (so với cell) | 5 A | BM3451, Rsense |
| VSYS | OR giữa +V_USB (qua D5) và P+ (qua Q3) | 7,5–19,6 V | ≈ 1,7 A | LM2596 |
| +5V | LM2596 (trước lọc) | 5,0 V ±4 % | 2 A (3 A đỉnh) | FB, L3 |
| +5V_OUT | Sau lọc LC | ≈ 4,95 V | 2 A | USB-C J4 |
| GND (= P−) | Mass hệ thống | 0 V | — | Mọi khối trừ phần trong BMS |

---

## 3. Vùng 1 – Đầu vào USB-C PD (CH224Q, mạch gốc)

Giữ nguyên mạch gốc của FEDEVEL; chỉ đổi footprint điện trở/tụ (0402 → 0603, rồi 0603 → 0805 ngày 2026-12-02).

### 3.1 Nguyên lý
- Adapter USB-C PD ban đầu chỉ cấp **5 V**. CH224Q (U1) là **PD sink controller**: nó nhận diện hướng cắm và giao tiếp với adapter qua **CC1/CC2** (giao thức BMC), rồi chọn một mức PDO. Sau khi adapter đồng ý, VBUS nhảy lên mức đó.
- Mức áp xin được chọn bằng **CFG1..CFG3**: mỗi chân được kéo lên +3V3 qua 10 kΩ (R4, R5, R6), còn DIP SW1 gạt ON thì kéo chân đó xuống GND.

  | CFG1 | CFG2 | CFG3 | VBUS |
  |---|---|---|---|
  | 1 | X | X | 5 V |
  | 0 | 0 | 0 | 9 V |
  | 0 | 0 | 1 | 12 V |
  | **0** | **1** | **1** | **20 V ← dùng cho bản này** |
  | 0 | 1 | 0 | 28 V (EPR) – **không dùng**: vượt dải 28 V của CN3703 khi có sai số |

- **Đối chiếu [DS:CH224] V2.0 (WCH, `PCB/CH224_datasheet_V2.0_CN.pdf`), bảng 5-2 "I/O 电平配置":** CFG1 = 0, CFG2 = 1, CFG3 = 1 → **20 V** ✅, đúng với bảng trên schematic.
  - Mức "0" = **nối thẳng GND**, đúng như DIP SW1 làm. Mức "1": CFG2/CFG3 có sẵn điện trở kéo lên bên trong (7–15 kΩ) và chịu được 3,3 V hoặc 5 V. CFG1 kéo lên bằng R4 10 kΩ lên +3V3.
  - **Giới hạn tuyệt đối:**

    | Chân | Tối đa | Trong mạch này |
    |---|---|---|
    | CFG1, DP, DM | **3,8 V** | +3V3 ✅ (không được kéo CFG1 lên VBUS bằng điện trở nhỏ) |
    | CFG2, CFG3 | 6,5 V | 3,3 V ✅ |
    | VHV, VBUS, CC, PG | 32 V | 20 V ✅ |
    | Dải làm việc VHV | 3,3–30 V | 20 V ✅ |

  - **Thứ tự khởi động:** CFG1 bị SW1 kéo thẳng xuống GND, còn CFG2/CFG3 có kéo lên nội. Vì vậy mức 20 V được đọc đúng ngay cả khi +3V3 lên chậm hơn VBUS 5 V lúc cắm.
  - VHV có tụ 1 µF (C3) và VBUS nối chung với VHV, đúng yêu cầu của datasheet.
- **D+/D−** của cả hai hướng cắm được nối chung vào DP/DM của CH224Q (dùng cho các giao thức sạc nhanh cũ). D1, D2 (BTR06D3-TP, vỏ 0603; đổi từ GG0402052R542P 0402 ngày 2026-12-02, xem `design/tvs-esd-usb-0402-sang-0603.md`) chống ESD cho hai đường này.
- **PG** là ngõ open-drain, tích cực mức thấp; R2 10 kΩ kéo lên +3V3. Khi đã đạt mức áp xin, PG = 0. Khi chưa đạt hoặc lỗi, PG = 1.

### 3.2 LED lỗi (Q1, LED1, R1)
- PG = 1 → Q1 (2N7002) dẫn → LED1 đỏ sáng, báo adapter không cấp được mức áp đã chọn.
- Dòng LED: I = (3,3 − V_F) / R1 = (3,3 − 2,0) / 1 kΩ ≈ **1,3 mA**.

### 3.3 LED báo mức áp (U3 MC14051 + LED2–6)
- MC14051 là bộ chọn kênh analog 8:1. Chân chung X nối +3V3; ba chân địa chỉ A/B/C lấy đúng CFG3/CFG2/CFG1, nên kênh được chọn trùng với mức áp: X0 = 9 V, X1 = 12 V, X2 = 28 V, X3 = 20 V, X4–X7 = 5 V.
- **INH nối PG**: chỉ khi đạt áp (PG = 0) thì một LED xanh sáng; khi lỗi thì tắt hết.
- Dòng LED ≈ (3,3 − 2,0) / (1 kΩ + R_on) ≈ 0,5–1 mA (R_on của 4051 ở VDD = 3,3 V vào khoảng vài trăm Ω).

### 3.4 Nguồn 3,3 V (U2 TPS70933)
- LDO chịu đầu vào tới 30 V (tuyệt đối 32 V), dòng 150 mA, Iq ≈ 1 µA.
- **Chân EN để hở** (R9 không lắp) là đúng theo [DS:TPS709]: EN có nguồn dòng 300 nA kéo lên, nên LDO tự bật. **Không được** nối EN vào VIN, vì EN chỉ chịu tối đa 7 V.
- Tụ: C6 1 µF ở đầu vào; C7–C9 tổng 3 µF ở đầu ra (datasheet yêu cầu ≥ 2,2 µF gốm).
- Nhiệt: P = (20 − 3,3) × 5 mA ≈ **0,084 W** → ΔT = 0,084 × 212 °C/W (SOT-23-5) ≈ **+18 °C**.

### 3.5 Chế độ I2C (J3) – vì sao không cần
- [DS:CH224] mục 5.2.3: **I2C chỉ tự bật khi CH224Q dùng cấu hình bằng một điện trở** (CFG1 nối GND qua Rset: 6,8 k = 9 V, 24 k = 12 V, 56 k = 15 V, **120 k = 20 V**, 210 k = 28 V). Khi đó CFG2/CFG3 thành SCL/SDA, địa chỉ 7 bit 0x22 hoặc 0x23.
- Mạch này dùng **cấu hình theo mức I/O** (SW1), nên I2C không hoạt động. J3 để trống không ảnh hưởng gì.
- **Muốn dùng I2C** (cho vi điều khiển đọc trạng thái, đọc dòng tối đa của adapter ở thanh ghi 0x50, xin PPS/AVS):
  - Bỏ R4 10 kΩ, vì nó kéo lên song song với Rset và làm sai giá trị đọc.
  - Lắp Rset trên CFG1 ở vị trí R7, giá trị **120 kΩ** cho 20 V (R7 hiện ghi 6,8 kΩ = 9 V, không lắp).
  - Gạt **cả 3 công tắc SW1 về OFF**.
  - Hàn J3. Khi đó các LED báo áp (MC14051) không còn đúng.
- R8 1 kΩ (CC2 → GND, không lắp) chỉ dùng cho tính năng giả lập eMarker khi xin > 20 V hoặc > 60 W bằng đầu Type-C đực. Ở 20 V / ≈ 35 W không cần R8.

### 3.6 Bảng nối chân
| U1 CH224Q | Net | | U2 TPS70933 | Net |
|---|---|---|---|---|
| 1 VHV | +V_USB (C3 1 µF) | | 1 IN | +V_USB |
| 2 CFG2/SCL | CFG2_SCL | | 2 GND | GND |
| 3 CFG3/SDA | CFG3_SDA | | 3 EN | EN_3V3 (R9, không lắp) |
| 4 DP / 5 DM | USB_P / USB_N | | 4 NC | — |
| 6 CC2 / 7 CC1 | CC2 / CC1 | | 5 OUT | +3V3 |
| 8 VBUS | +V_USB | | | |
| 9 CFG1 | CFG1 | | | |
| 10 PG | PG | | | |
| 11 EP | GND | | | |

**J1 (USB-C vào):** A4/A9/B4/B9 → +V_USB · A5 → CC1 · B5 → CC2 · A6/B6 → USB_P · A7/B7 → USB_N · A1/A12/B1/B12/SH → GND · SBU1/SBU2 để trống.
**J2 (cầu đấu VBUS thô):** chân 2 = +V_USB, chân 1 = GND.

---

## 4. Vùng 2a – Bộ sạc pin 3S (CN3703)

### 4.1 Nguyên lý
CN3703 là bộ sạc **buck PWM 300 kHz** dùng MOSFET kênh P bên ngoài (Q2). Chu trình sạc [DS:CN3703]:
1. **Nhỏ giọt (trickle):** khi V_BAT < 8,4 V, sạc bằng 15 % dòng cài đặt để hồi phục pin xả sâu.
2. **Dòng hằng (CC):** dòng được giữ bằng 200 mV / R_CS.
3. **Áp hằng (CV):** khi pin gần 12,6 V (±1 %), dòng giảm dần.
4. **Ngắt sạc** khi dòng xuống tới I_EOC; **tự sạc lại** khi V_BAT < 12 V.
5. **Ngủ** khi VCC − V_BAT < V_SLP (0,32–0,52 V) hoặc VCC dưới ngưỡng UVLO (≈ 6 V).

Vì là mạch hạ áp, **VCC phải cao hơn rõ rệt so với 12,6 V**: V_BAT,max ≈ D_max × (VCC − V_D1) − I × (R_L + R_CS), với D_max = 94 %.
- Với VCC = 12 V: V_BAT,max ≈ 0,94 × 11,6 − 0,3 ≈ 10,6 V → pin chỉ đầy khoảng 30–50 %. **Đây là lý do không dùng nguồn 12 V.**
- Với VCC = 20 V: dư nhiều.

### 4.2 Tính toán
| Đại lượng | Công thức / nguồn | Giá trị |
|---|---|---|
| Dòng sạc CC | I_CH = 0,2 V / R15 = 0,2 / 0,13 | **1,54 A** |
| Dòng nhỏ giọt | 15 % × I_CH | 0,23 A (khi V_BAT < 8,4 V) |
| Dòng ngắt sạc (EOC nối GND, R_ext = 0) | I_EOC = 1,278 × (14350 + R_ext) / (R_CS × 10⁶) | **0,141 A** (9,2 % I_CH) |
| Công suất R15 | 0,2 V × 1,54 A | 0,31 W → dùng **2010, 0,75 W** |
| Gợn dòng L1 (lớn nhất ở V_BAT = VCC/2 = 10 V) | ΔI_L = (VCC − V_BAT)·V_BAT / (VCC · f · L) = 10 × 10 / (20 × 300 k × 33 µ) | **0,51 A** (≈ 0,33 I_CH; datasheet khuyên ≈ 0,4 I_CH) |
| Dòng đỉnh L1 | I_CH + ΔI_L / 2 | 1,8 A → chọn L1 **33 µH, Isat ≥ 2,5 A** (bảng 2: 1–2 A, VCC ≥ 20 V → 30–40 µH) |
| Tổn hao Q2 | P_D = V_BAT/VCC × R_ds(on) × I_CH² × (1 + 0,005 ΔT) = 12,6/20 × 0,05 × 1,54² × 1,125 | **≈ 0,084 W** |
| Áp cổng Q2 | DRV kẹp ≤ VCC − 8 V; swing ≈ 6,5 V | AO4459 logic level, V_GS ±20 V ✅ |
| Diode D3 (chặn ngược) và D4 (bắt) | ≥ I_CH, ≥ VCC | SS34: 40 V, 3 A ✅ |
| Dòng RMS tụ vào | ≈ I_CH / 2 | 0,77 A → C10 + C11 = 2 × 10 µF / 50 V X7R 1210 |
| Tụ ra | Datasheet: 10 µF gốm | C13 + C14 = 2 × 10 µF / 25 V |
| Điện trở xả VCC (R16) | Xả dòng rò của D3 về VCC khi ngủ | 20 kΩ, P = 20² / 20 k = 20 mW |
| Ngưỡng quá áp pin | 1,08 × V_REG | 13,6 V (nhả ở 12,6 V) |
| NTC (RT1 10 kΩ B3435, dòng kéo 50 µA) | Nóng: 50 µA × 3,5 kΩ = 0,175 V (50 °C); lạnh: 50 µA × 32 kΩ = 1,6 V (0 °C) | Chỉ sạc trong cửa sổ 0–50 °C |
| LED CHRG / DONE | I = (20 − 2) / 6,8 kΩ | 2,6 mA; P_R = 18² / 6,8 k = 48 mW |
| Thời gian sạc (pin 2500 mAh) | CC ≈ 0,8 × 2,5 Ah / 1,54 A + CV ≈ 0,5–1 h | ≈ 2–2,5 h |

**Bù vòng điều khiển** (theo datasheet): COM1 = 470 pF; COM2 = 120 Ω nối tiếp 220 nF; COM3 = 100 nF. Cả ba tụ về **GND tương tự** của IC.

### 4.3 Bảng nối chân U4 CN3703
| Chân | Net | Nối với |
|---|---|---|
| 15 VCC | +V_USB | C10, C11 (10 µF/50 V), R16 20 kΩ, nguồn của Q2 |
| 1 VG | CHG_VG | C12 100 nF nối về VCC |
| 16 DRV | CHG_DRV | Cổng Q2 (AO4459) |
| — | Q2 drain → D3 anode | D3 cathode = CHG_SW |
| — | CHG_SW | D3 K, D4 K (D4 A → GND), L1 chân 1 |
| 13 CSP | CHG_CSP | L1 chân 2, R15 chân 1 (đo Kelvin) |
| 14 BAT | P+ | R15 chân 2, C13, C14, pin (qua F1) |
| 4 ~CHRG | CHG_CHRG | LED7 đỏ ← R18 6,8 kΩ ← +V_USB |
| 5 ~DONE | CHG_DONE | LED8 xanh ← R19 6,8 kΩ ← +V_USB |
| 6 TEMP | CHG_TEMP | RT1 NTC 10 kΩ → GND |
| 7 EOC, 10 test, 3 GND, 2 PGND | GND | |
| 8 / 9 / 11 COM1 / COM2 / COM3 | | C15 470 pF / R17 120 Ω + C16 220 nF / C17 100 nF |
| 12 NC | — | |

---

## 5. Vùng 2b – Power path

### 5.1 Vì sao cần
Nếu tải 5 V lấy điện thẳng từ pin trong lúc sạc, dòng tải cộng vào dòng sạc. CN3703 khi đó không bao giờ thấy dòng xuống dưới I_EOC = 0,14 A để ngắt, nên pin bị giữ ở 12,6 V liên tục và tuổi thọ cell giảm. Power path giải quyết bằng cách cho tải lấy điện từ adapter khi adapter còn cắm.

### 5.2 Nguyên lý
- **D5 (SS34):** +V_USB → VSYS, khi có adapter.
- **Q3 (AO4459, P-MOS):** source = VSYS, drain = P+. Diode thân dẫn từ P+ sang VSYS, nên LM2596 luôn có điện từ pin ngay cả lúc Q3 chưa mở.
- **Cổng Q3:** R20 1 kΩ từ +V_USB, R21 100 kΩ xuống GND.

| Trạng thái | V_G | V_S (VSYS) | V_GS | Q3 | LM2596 lấy điện từ |
|---|---|---|---|---|---|
| Có adapter 20 V | 20 × 100 / 101 = 19,8 V | 20 − 0,4 = 19,6 V | +0,2 V | Tắt | Adapter (qua D5) |
| Adapter chỉ cấp 5 V (PD thất bại) | 4,95 V | ≈ P+ (qua diode thân) | ≈ −7 V | Dẫn | Pin |
| Không có adapter | 0 V | ≈ P+ (7,5–12,6 V) | −7,5 … −12,6 V (giới hạn ±20 V) | Dẫn | Pin |

### 5.3 Tính toán
- Dòng D5 (adapter, tải 5 V / 2 A, η ≈ 0,8): I = 10 W / (0,8 × 19,6 V) = **0,64 A** → P = 0,64 × 0,4 = 0,26 W ✅ (SMA).
- Dòng Q3 (chạy pin): I = 12,5 W / V_P+ = 0,99 A (12,6 V) … 1,67 A (7,5 V) → P = I² × R_ds ≈ 1,67² × 0,05 = **0,14 W** ✅.

---

## 6. Vùng 4 – Bảo vệ pin 3S (BM3451)

### 6.1 Nguyên lý
- BM3451 giám sát **từng cell**. Hai N-MOSFET mắc ngược nhau (chung drain BMS_MID) nằm ở **cực âm**:
  - **Q7 (DO):** ngắt xả.
  - **Q8 (CO):** ngắt sạc.
- Dòng được đo bằng điện trở **Rsense R37** nằm giữa B− và Q7. Chân VIN đo áp trên R37 (so với GND của IC = B−).
- Kiểu **chung cổng**: bộ sạc và tải cùng nối P+ / P−.
- **Cấu hình 3 cell** (Chart 5, Figure 6(c)): SET = VC1 = VC2 = B−; ba cell nối vào VC3, VC4, VC5 qua lọc RC 1 kΩ / 1 µF.
- Bản **BM3451VJDC-T28A** (TSSOP-28, có chân cân bằng).

### 6.2 Ngưỡng và thời gian trễ
| Bảo vệ | Ngưỡng (VJDC) | Trễ | Tính |
|---|---|---|---|
| Quá nạp | 4,300 V/cell ±25 mV, nhả 4,200 V | T_OV = 10⁷ × C26 = 10⁷ × 0,1 µF | **1 s** |
| Quá xả | 2,500 V/cell ±80 mV (pin 7,5 V), nhả 2,700 V | T_OVD = 10⁷ × C27 | **1 s** |
| Quá dòng xả 1 | V_OC1 = 0,1 V → I = 0,1 / 0,02 | T_OC1 = 2·10⁶ × C28 | **5 A** (±15 %: 4,25–5,75 A), **0,2 s** |
| Quá dòng xả 2 | V_OC2 = 0,4 V → 0,4 / 0,02 | T_OC2 = 2·10⁵ × C29 | **20 A**, **20 ms** |
| Ngắn mạch | V_SHORT = 0,8 V → 0,8 / 0,02 | 100–600 µs (cố định) | **40 A** |
| Quá dòng sạc | V_OVCC = −0,1 V → 0,1 / 0,02 | 10–30 ms | **5 A** (±0,03 V: 3,5–6,5 A) |
| Quá nhiệt khi sạc | R_TRH = 2 × R_NTC(55 °C) = 2 × 3,5 kΩ ≈ 7 kΩ → R32 = **6,98 kΩ** | — | Ngắt ở 55 °C, nhả ở 50 °C |
| Quá nhiệt khi xả | R_NTC = 0,54 × 3,5 kΩ = 1,89 kΩ | — | Ngắt ở 75 °C, nhả ở 60 °C |
| Cân bằng cell | ≥ 4,12 V/cell → bật nhánh xả | — | I_bal ≈ 4,12 / 100 Ω ≈ **41 mA**, P = 4,2² / 100 = **0,18 W** (điện trở 1206, 0,25 W) |
| Đứt dây cell | Phát hiện mất VC3..VC5 | — | Tắt cả CO và DO |

- **Nhả trạng thái:** quá dòng xả và ngắn mạch chỉ nhả khi tháo tải; quá dòng sạc chỉ nhả khi rút bộ sạc; quá xả nhả khi cắm sạc (VM < −100 mV và mọi cell > V_DET2).
- **Công suất Rsense (20 mΩ, 2512, 1 W):** ở dòng xả lớn nhất ≈ 2,5 A: 2,5² × 0,02 = 0,125 W; ngay ngưỡng OC1 5 A: **0,5 W** ✅.
- **Tổn hao MOSFET Q7/Q8** (AO4406A, R_ds ≈ 12 mΩ khi V_GS ≥ 7,5 V): 2,5² × 0,012 ≈ 0,075 W mỗi con.
- **Dòng tiêu thụ của IC:** ≈ 25 µA khi bật NTC, 6 µA khi ngủ.

### 6.3 Giá trị linh kiện (so với bảng 6 của datasheet)
| Ký hiệu datasheet | Linh kiện | Giá trị | Dải cho phép |
|---|---|---|---|
| RVCC / CVCC | R22 / C22 | 1 kΩ / 10 µF 50 V | 100–1000 Ω / 10–100 µF |
| R3–R5 (lọc cell) | R23, R24, R25 | 1 kΩ | 100–1000 Ω |
| C3–C5 | C23, C24, C25 | 1 µF 50 V | 0,1–10 µF, chịu > 50 V |
| RB3–RB5 | R26, R28, R30 | 4,7 MΩ | 3–10 MΩ |
| R10–R12 (xả cân bằng) | R27, R29, R31 | 100 Ω, 1206 | 10–200 Ω |
| R6, R7 (DOIN/COIN → VCC) | R38, R39 | 1 MΩ | 1–2 MΩ |
| RVM | R33 | 220 kΩ | 10–500 kΩ |
| RCO, RS | R34, R36 | 10 MΩ | 5–15 MΩ |
| RDO | R35 | 2 kΩ | 1–10 kΩ |
| Rsense | R37 | 20 mΩ, 2512, 1 W | 1–20 mΩ |
| RNTC / RTRH | RT2 / R32 | 10 kΩ 103AT / 6,98 kΩ | 10 kΩ / 7 kΩ |
| COV, COVD, COC1, COC2 | C26–C29 | 100 nF | 0,1 µF |
| FET cân bằng | Q4–Q6 2N7002 | 60 V / 115 mA | — |
| FET bảo vệ | Q7 (DO), Q8 (CO) AO4406A | 30 V, V_GS ±20 V | ≥ điện áp pin + dư |

### 6.4 Bảng nối chân U6 BM3451 (TSSOP-28)
| Chân | Net | Nối với |
|---|---|---|
| 28 VCC | BMS_VCC | R22 1 kΩ ← BAT+; C22 → B−; R38/R39 (kéo lên DOIN/COIN) |
| 27 VC5 | BMS_VC5 | R25 1 kΩ ← BAT+ (đỉnh cell 3); C25 → B− |
| 25 VC4 | BMS_VC4 | R24 1 kΩ ← CELL2; C24 → B− |
| 23 VC3 | BMS_VC3 | R23 1 kΩ ← CELL1; C23 → B− |
| 21 VC2, 19 VC1, 16 SET, 17 GND | B− | Chọn 3 cell |
| 26 / 24 / 22 BAL5 / BAL4 / BAL3 | BMS_BAL5/4/3 | R30/R28/R26 4,7 MΩ → cổng Q6/Q5/Q4 |
| — | Q4: S = B−, D → R27 → CELL1 · Q5: S = CELL1, D → R29 → CELL2 · Q6: S = CELL2, D → R31 → BAT+ | Xả cân bằng từng cell |
| 4 TOV, 5 TOVD, 6 TOC1, 7 TOC2 | | C26..C29 100 nF → B− |
| 8 NTC / 9 TRH | | RT2 → B− / R32 6,98 kΩ → B− |
| 10 VM | BMS_VM | R33 220 kΩ → P− (GND) |
| 11 CO | BMS_CO | Cổng Q8; R34 10 MΩ → P− |
| 12 DO | BMS_DO | R35 2 kΩ → cổng Q7 (BMS_DOG) |
| 14 VIN | BMS_N | Nút giữa R37 và source Q7; R36 10 MΩ → P− |
| 2 DOIN, 3 COIN | | R38, R39 1 MΩ → VCC (dùng 1 chip) |
| 1 BALUP, 13 BALDN, 15 OCCT, 18 BAL1, 20 BAL2 | — | Để hở (theo Figure 6(c)) |

**Đường dòng chính:** J6 chân 2 (B−) → R37 → Q7 (S: BMS_N, D: BMS_MID) → Q8 (D: BMS_MID, S: GND = P−).
**Connector pin:**
- J6 (dây dòng lớn): chân 1 = BAT+, chân 2 = B−.
- J5 (JST XH-4P dây cân bằng): 1 = B−, 2 = CELL1 (+ cell 1), 3 = CELL2 (+ cell 2), 4 = BAT+.
- F1 5 A nằm giữa BAT+ và P+.

---

## 7. Vùng 3 – Hạ áp 5 V (LM2596), lọc LC và USB-C ra

### 7.1 Nguyên lý buck
- LM2596S-5.0 (U5) có công tắc bên trong và tần số cố định 150 kHz. Khi công tắc đóng, dòng tăng trong L2; khi mở, dòng chạy vòng qua D6 (Schottky).
- Áp ra được giữ bởi chân FB nối thẳng vào +5V (bản 5 V cố định).
- ON/OFF nối GND để luôn bật.

### 7.2 Tính toán (V_out = 5 V, I_out = 2 A)
| Đại lượng | Công thức | Adapter (VSYS 19,6 V) | Pin 12,6 V | Pin 7,5 V |
|---|---|---|---|---|
| Duty | D ≈ V_out / V_in | 0,26 | 0,40 | 0,67 (≈ 0,75 tính cả sụt áp) |
| Gợn dòng L2 (47 µH) | ΔI = (V_in − V_out)·D / (f·L) | 0,53 A | 0,43 A | 0,24 A |
| Dòng đỉnh L2 | I_out + ΔI/2 | 2,27 A | 2,22 A | 2,12 A |
| Dòng RMS tụ vào | I_out·√(D(1 − D)) | 0,87 A | 0,98 A | 0,94 A |
| Dòng trung bình D6 | I_out·(1 − D) | 1,48 A | 1,2 A | 0,66 A |

**Chọn linh kiện** (bảng 9-3, 9-4 của [DS:LM2596]):
| Linh kiện | Giá trị | Lý do |
|---|---|---|
| L2 | 47 µH, Isat ≥ 3,5 A (12 × 12 mm) | V_in > 15 V, 3 A → 47 µH (L39); đỉnh 2,3 A ✅ |
| C18 (Cin) | 470 µF / 35 V điện phân low-ESR, I_rms ≥ 1 A | ≥ 1,5 × V_in max = 29,4 V |
| C19 | 1 µF / 50 V gốm | Lọc nhiễu tần số cao ở chân VIN |
| C20 (Cout) | 330 µF / 35 V low-ESR | 82–820 µF |
| C21 | 100 nF | Lọc tần số cao ở +5V |
| D6 | SK54 (40 V, 5 A, SMC) | V_R ≥ 1,25 × 19,6 = 24,5 V; chịu ngắn mạch đầu ra; P_D ≈ 1,48 × 0,5 ≈ 0,75 W |

**Hiệu suất và nhiệt:**
- Datasheet: η ≈ 80 % ở 12 V / 3 A. Ở 2 A ước khoảng 82–85 % → tổn hao ≈ 1,8–2,2 W, trong đó U5 chịu khoảng 1–1,3 W.
- TO-263 có R_θJA ≈ 30–50 °C/W tùy diện tích đồng → cần khoảng 6 cm² đồng và via tản nhiệt xuống In1/In2.
- **Áp ra tầng 1:** 5,0 V ±4 % (4,8–5,2 V ở 25 °C); gợn ≈ 0,5–3 % (25–150 mV), kèm gai mỗi lần chuyển mạch.

### 7.3 Lọc LC sau buck (để 5 V thật sạch)
Theo [DS:LM2596] mục 9.1.6: cuộn 1–5 µH điện trở DC thấp + tụ ESR thấp, đặt **ngoài vòng FB**.

| Thành phần | Giá trị |
|---|---|
| L3 | 2,2 µH, Bourns SRN6045TA-2R2M (Isat ≥ 3,5 A, DCR ≤ 25 mΩ) |
| C30 | 100 µF / 10 V polymer (ESR ≈ 40–70 mΩ) – vừa lọc vừa **dập cộng hưởng** |
| C31, C32 | 22 µF / 10 V gốm + 100 nF gốm – chặn gai tần số cao |

- Tần số cắt: f_c = 1 / (2π √(L·C)) = 1 / (2π √(2,2 µH × ≈ 110 µF)) ≈ **10,2 kHz**.
- Suy giảm ở 150 kHz: (150 / 10,2)² ≈ 215 lần ≈ **−47 dB** → gợn 50 mV còn ≈ 0,23 mV.
- Trở kháng đặc tính: Z₀ = √(L/C) = √(2,2 µ / 110 µ) ≈ 0,14 Ω; Q ≈ Z₀ / ESR(C30) ≈ 2–3,5, nên đỉnh cộng hưởng được dập vừa phải.
- Sụt áp DC qua L3: 2 A × 25 mΩ = **≤ 50 mV** → +5V_OUT ≈ 4,95 V. FB vẫn lấy trước L3 để LM2596 ổn định vòng.

### 7.4 Cổng USB-C ra (J4) – vai trò nguồn (source)
- Footprint GCT USB4125 (6 chân, chỉ cấp nguồn): VBUS (A9, B9), GND (A12, B12, vỏ), CC1 (A5), CC2 (B5).
- **Rp:** R40, R41 = 22 kΩ 1 % từ +5V_OUT lên CC1/CC2 → báo cho thiết bị nhận mức **5 V / 1,5 A**. Kiểm tra: phía thiết bị nhận có Rd = 5,1 kΩ → V_CC = 5 × 5,1 / (22 + 5,1) = **0,94 V**, nằm trong dải 0,66–1,23 V của mức 1,5 A ✅.
- **D7 SMAJ6.0A:** V_RWM = 6,0 V ≥ VBUS max 5,5 V; V_BR ≥ 6,67 V; kẹp ≈ 10,3 V. Chống ESD và xung khi cắm rút.
- **VBUS luôn có điện** (không có bộ phát hiện thiết bị nhận) → chỉ cắm sang thiết bị nhận như board cảm biến.

### 7.5 Bảng nối chân U5 LM2596
| Chân | Net | Nối với |
|---|---|---|
| 1 VIN | VSYS | C18 470 µF, C19 1 µF |
| 2 OUT | BUCK_SW | D6 cathode, L2 chân 1 |
| 3 GND (gồm cả tab) | GND | |
| 4 FB | +5V | L2 chân 2, C20, C21, L3 chân 1 |
| 5 ~ON/OFF | GND | Luôn bật |

---

## 8. Phối hợp giữa các khối và quỹ công suất

### 8.1 Phối hợp ngưỡng
| Kiểm tra | Giá trị | Kết quả |
|---|---|---|
| CV của CN3703 so với quá nạp của BM3451 | 4,20 V/cell < 4,30 V/cell | ✅ không ngắt nhầm |
| Quá áp của CN3703 (lớp bảo vệ thứ hai) | 13,6 V = 4,53 V/cell | ✅ |
| Ngưỡng nhỏ giọt so với ngắt xả | 8,4 V (2,8 V/cell) > 7,5 V | ✅ |
| Dòng sạc so với ngưỡng quá dòng sạc | 1,54 A < 5 A (tối thiểu 3,5 A) | ✅ |
| Dòng xả lớn nhất so với OC1 | 12,5 W / 0,8 / 7,5 V ≈ 2,1 A < 4,25 A | ✅ |
| Cầu chì F1 | 5 A (≥ 24 V), sau OC1 và trước khi dây pin quá tải | ✅ lớp bảo vệ thứ hai |
| Áp tối thiểu LM2596 | Pin 7,5 V > 7 V (bản 5 V) | ✅ (tải ≤ 2 A) |
| VCC của CN3703 | 20 V < 28 V | ✅ (**SW1 không được để 28 V**) |

### 8.2 Quỹ công suất
| Chế độ | Tính | Kết quả |
|---|---|---|
| Có adapter, đang sạc + tải đầy | Sạc 12,6 × 1,54 / 0,9 ≈ 21,6 W + tải 10 W / 0,8 = 12,5 W + phụ ≈ 0,2 W | ≈ **34 W ≈ 1,7 A ở 20 V** → adapter ≥ 45 W |
| Chạy pin, tải 0,5 A ở 5 V | 2,5 W / 0,85 ≈ 2,9 W; pin 2500 mAh × 11,1 V = 27,8 Wh | ≈ 9 h (≈ 7,5 h nếu chỉ dùng 80 % dung lượng) |
| Dòng chờ từ pin (không tải) | LM2596 ≈ 5 mA + BM3451 25 µA + CN3703 ngủ ≈ 14 µA | ≈ 5 mA → tự xả ≈ 500 h với pin 2500 mAh |

---

## 9. Sơ đồ mass (GND)

- **GND hệ thống = P−**, tức phía sau hai MOSFET bảo vệ Q7/Q8. Mọi khối dùng P− làm mass: CH224Q, CN3703, LM2596, USB-C ra, hai mặt phẳng In1/In2.
- **B−** (cực âm pin) **chỉ tồn tại trong khối BMS**: J6/J5 chân B−, R37, chân GND/VC1/VC2/SET và các tụ của BM3451, source của Q4.
- **Tuyệt đối không nối B− với GND** ở chỗ nào khác, kể cả qua vỏ hộp hay qua cáp USB khi nạp code cho ESP32. Nếu nối, mạch bảo vệ quá dòng và ngắn mạch bị vô hiệu.
- Chân GND của BM3451 không bao giờ được hở so với pin ([DS:BM3451] mục 8): **cắm dây B− trước tiên**.

---

## 10. PCB: kích thước, xếp chồng, bố trí, ràng buộc

### 10.1 Kích thước và stackup
- **50,8 × 104 mm** (rút từ 118 mm ngày 2026-12-01), bo góc R2,54 (chiều rộng bằng board AIR_QUALITY_SENSOR).
- 4 lớp, stackup JLC04161H-7628, 1,6 mm:

  | Lớp | Vai trò | Chiều dày |
  |---|---|---|
  | F.Cu | Tín hiệu / nguồn | 35 µm |
  | Prepreg | | 0,2104 mm |
  | In1.Cu | GND liền khối | 15 µm |
  | Core | | 1,065 mm |
  | In2.Cu | Nguồn chia vùng (mục 10.1b) | 15 µm |
  | Prepreg | | 0,2104 mm |
  | B.Cu | Tín hiệu / nguồn | 35 µm |

### 10.1b Chia vùng đồng lớp nguồn In2
- **In1.Cu = GND liền khối** (vùng `GND_In1`). Đây là mặt tham chiếu cho F.Cu ngay sát (prepreg 0,21 mm) và đường hồi dòng cho mọi mạch chuyển mạch.
- **In2.Cu = lớp nguồn chia vùng** (tên lớp "PWR"). Mỗi vùng nằm dưới khu linh kiện dùng mức áp đó. Tọa độ tính từ góc trên trái board:

  | Vùng | Net | Mức áp | Khu vực (mm) | Nối vào vùng bằng |
  |---|---|---|---|---|
  | PWR_VUSB_20V | +V_USB | 20 V | Toàn bộ phần In2 từ y 0,5 tới 68, trừ vùng +3V3 (gồm cả khối BMS và dải J5). Có khấc phủ J1 VBUS/U2/C2/C3/C6, và 2 lưỡi hẹp: x 40,4–43,2 xuống U4.15; x 12,7–14 xuống R20.1 | J2 chân 2 (xuyên lỗ); via ở J1, U1, U2, C2/C3/C6, C10/C11, Q2, C12, R16, R18/R19, D5.2, U4.15, R20.1 |
  | PWR_3V3 | +3V3 | 3,3 V | x 0,5–35,6 × y 17,6–33,1, trừ khấc của +V_USB | Via ở U2 OUT, C7–C9, R1/R2/R4–R6, U3 |
  | PWR_P+_12V6 | P+ | 7,5–12,6 V | x 20,3–50,3 × y 68,3–77,3, khoét chỗ lưỡi +V_USB tới U4.15 | Via ở R15.2, C13/C14, U4.14, Q3 drain. F1.2 (khối BMS) nối bằng dây lớp ngoài |
  | PWR_VSYS | VSYS | 7,5–19,6 V | Lưỡi x 0,5–20 × y 68,3–77,6 (khoét chỗ lưỡi +V_USB tới R20.1), cộng toàn bộ hàng trên của khối buck x 0,5–50,3 × y 77,6–90,3 | Via ở D5.1, Q3 source, C18, C19, U5 VIN |
  | PWR_5V_OUT | +5V_OUT | ≈ 4,95 V | x 0,5–50,3 × y 90,6–103,5 | Via ở L3.2, C30–C32, D7, R40/R41, J4 VBUS |

  - **2026-12-02 – người thiết kế tự chỉnh vùng; đã nắn thẳng cạnh.** Hình dạng hiện tại (tọa độ tính từ góc board):
    - +V_USB: y 0,5–67,6 trừ +3V3; một bậc ở x 15,3 (y 16,5 / 24,1); cột phải x 36–50,3. Đã bỏ hai lưỡi tới U4.15 và R20.1.
    - +3V3: (0,5; 24,9)–(15,9; 24,9)–(15,9; 17,5)–(35,6; 17,5)–(35,6; 32,0)–(0,5; 32,0).
    - P+: x 20,3–50,3 × y 68,3–77,3.
    - VSYS: lưỡi x 0,5–20 × y 68,3–77,6, cộng dải y 77,6–90,3.
    - +5V_OUT: y 90,6–103,5.
    - Mọi cạnh đều ngang/dọc tuyệt đối, không còn gấp khúc. Board đã được dời tới gốc KiCad (194,825; 52,05); vùng In1/In2 được dời theo.
    - Pad nguồn nằm trên vùng khác net: F1.2; R20.1 và U4.15 (đi dây mảnh); D5.2 nằm vắt mép dưới của +V_USB (y 67,6).
  - **2026-12-01 – phủ kín In2:** 5 vùng chia nhau toàn bộ lớp In2, giữa các vùng chỉ còn khe 0,3 mm. Phần trước đây là vùng P+ (BMS) nay thuộc +V_USB; phần trước đây là vùng +5V (sau buck) nay thuộc VSYS.
  - Chỉ còn F1.2 (P+) nằm trên vùng khác net. Theo quyết định của người thiết kế, P+ (F1.2 → vùng P+) và +5V (L2.2 → L3.1, C20/C21, U5 FB) đi dây ở F.Cu/B.Cu.
  - Board đã bỏ hết dây; người thiết kế sẽ tự đi dây.

  - **Đã bỏ (2026-12-01):** vùng P+ dưới khối BMS (chỉ phục vụ F1.2) và vùng +5V sau buck (chỉ phục vụ 3 pad nằm sát nhau). Phần In2 ở hai chỗ đó **để trống**, không đổ GND.
  - P+ (F1.2 → vùng P+, khoảng 25 mm) và +5V (L2.2 → L3.1, C20, C21; U5 FB) đi dây ở F.Cu/B.Cu.
  - Quét lại sau khi xếp lại linh kiện: chỉ còn 3 pad nguồn nằm trên vùng khác net, đều là nhánh dòng nhỏ: F1.2 (cầu P+), U4.15 (VUSB_TAP_A), R20.1 (VUSB_TAP_B).

- **Thiết lập vùng:** khe cách giữa các vùng ≥ 0,3 mm; vùng cách pad 0,3 mm; độ dày nhỏ nhất 0,25 mm; thermal relief khe 0,3 mm, nhánh 0,5 mm. Pad GND (lỗ bắt vít, chân vỏ J1/J4, J2 chân 1, J6 chân 2) được khoét cách ly.
- **B−** (dòng tới 5 A, J6 → R37 → Q7) không nằm trên In2. B− sẽ đổ đồng ở F.Cu/B.Cu trong khối BMS.
- **Quy tắc khi đi dây:**
  - Tín hiệu nhanh (nút SW, CSP/BAT, CC, D+/D−) đi trên **F.Cu**, tham chiếu In1 GND liền khối.
  - Tránh đi tín hiệu ở **B.Cu** cắt ngang khe chia của In2.
  - Mỗi đường nguồn xuống In2 dùng ≥ 2 via (0,6/0,3 mm, chịu ≈ 1 A mỗi via), đặt sát pad tụ hoặc chân IC.
- **Giai đoạn 2 (2026-12-01, đã thay bằng bảng trên):** vùng BAT+ đổi thành P+; thêm lưỡi VSYS; thêm khấc +V_USB. Số pad nguồn nằm trên vùng khác net giảm từ 20 xuống 7, cả 7 đều là nhánh nhỏ đã có cách xử lý: R18, R19, R20, D5.2, U4.15 (vùng VUSB_TAP); L3.1, U5.4 (dây B.Cu). Bản cũ: `backup/*.before-g2.bak`.
- **Trạng thái hiện tại:** vùng đã đổ kín; chưa có dây và via; bốn vùng +3V3, P+, VSYS, +5V_OUT còn báo "isolated copper" vì chưa có via. Sẽ hết khi đi dây và đặt via.

### 10.2 Lỗ bắt vít và xếp chồng
Cập nhật 2026-12-02: board dài 90,5 mm. Board cảm biến nay chồng lên **phần dưới** board nguồn, bắt vào 4 lỗ MH3–MH6.

| Lỗ | Tọa độ tâm (mm, từ góc trên-trái) | Ghi chú |
|---|---|---|
| MH1 / MH2 | (4,262; 4,5) / (12,762; 4,5) | Do người thiết kế đặt, không thuộc mẫu board cảm biến |
| MH3 / MH4 | (4,336; 50,060) / (46,464; 50,060) | Mẫu board cảm biến, hàng trên |
| MH5 / MH6 | (4,336; 86,364) / (46,464; 86,364) | Mẫu board cảm biến, hàng dưới; cách mép dưới 4,136 mm |

- Mẫu lỗ đúng **42,128 × 36,304 mm**, như board cảm biến. Cột x 4,336 / 46,464 khớp hai mép trái/phải.
- Mẫu nằm thấp hơn vị trí bám mép dưới 0,2 mm, để MH4 tránh L1 (còn khe 0,1 mm giữa hai courtyard). Vì vậy board cảm biến thò quá mép dưới board nguồn 0,2 mm.
- Footprint `MountingHole_2.7mm_M2.5_DIN965_Pad` (khoan 2,7 mm, pad 4,7 mm, nối GND), giống board cảm biến. Khoảng cách lỗ **42,128 × 36,304 mm**.
- Board cảm biến chồng lên đoạn 0–45 mm. Phía dưới có J2, J6 (cầu đấu) và SW1 → dùng **trụ đồng M2.5 cao khoảng 15 mm** ❓ (kiểm chiều cao thực của cầu đấu). Gạt SW1 về 20 V trước khi lắp board cảm biến.

### 10.3 Bố trí (từ đầu đến cuối board)
| Đoạn y (mm) | Nội dung |
|---|---|
| 0–33 | Vùng 1 – mạch USB-C PD gốc, theo tọa độ pick-and-place FEDEVEL. J1 ở mép trái, J2 ở mép phải. |
| 33–56 | Vùng 4 – BMS: U6 ở giữa; tụ trễ/NTC bên trái; lọc RC cell bên phải; nhánh cân bằng; R37 → Q7 → Q8; J6/J5 ở mép trái. |
| 56–77,5 | Vùng 2 – sạc: C10/C11 → Q2 → D3/D4 → L1 → R15 (sát U4, đo Kelvin) → C13/C14 (hai bên R15). Hàng LED, R16 và D5 (đặt dọc) nằm trên dải +V_USB y 65–68,7. Power path Q3, R20/R21 bên trái. |
| 77,5–104 | Vùng 3 – LM2596: hàng trên C18, C19, U5, C20, C21; hàng dưới D6, L2, **L3 sát L2.2** (bên phải). J4 USB-C ở mép dưới **phía trái** (tâm x 13,5), C30–C32, D7, R40/R41 ngay trên J4; MH5/MH6. |

**Nguyên tắc layout áp dụng:**
- **[DS:CN3703]:**
  - Vòng Cin → Q2 → D3/D4 → L1 ngắn.
  - RCS sát cuộn cảm, hai đường CSP/BAT đi thành cặp sát nhau, nối Kelvin vào R15.
  - Tụ bù về GND tương tự; GND tương tự và GND công suất về GND hệ thống riêng rẽ.
- **[DS:LM2596] 9.4:** dây dòng lớn ngắn và rộng; Cin và diode sát IC; cuộn cảm xa đường FB.
- **[DS:BM3451]:** Rsense và các đường VC3–VC5 đi Kelvin, xa nút chuyển mạch.

**Chỉnh hướng linh kiện trước khi đi dây (2026-12-01):**
- **Q8 xoay 180°:** chân D của Q7 (x 23,5) và chân D của Q8 (x 27,0) quay vào nhau, nên đoạn /BMS_MID dòng 5 A chỉ dài khoảng 3,5 mm trên F.Cu. Chân S của Q8 (GND) chuyển ra phía phải (x 32) để đặt via xuống In1.
- **R15 xoay 180° (rot 270):** pad CSP (pad 1) quay lên phía L1.2, nên /CHG_CSP đi thẳng 7,7 mm. Pad P+ (pad 2) quay xuống phía C13/C14.
- **C18 xoay 180°:** pad + (VSYS) chuyển từ x 5,3 về x 13,7, gần U5.1 hơn 8,4 mm, nên vòng Cin của LM2596 ngắn lại.
- **D6 giữ nguyên:** đã nằm ngay dưới hàng chân U5, là vị trí chuẩn với vỏ TO-263. Dời đi đâu cũng đụng L3 hoặc L2.

### 10.4 Net class và rule (đã đặt, đã thử bằng DRC)
Độ rộng dây tính theo IPC-2221, lớp ngoài 35 µm, nhiệt độ tăng 10 °C: 1 A → 0,30 mm; 2 A → 0,78 mm; 2,5 A → 1,06 mm; 3 A → 1,37 mm; 5 A → 2,77 mm. Hai lớp trong chỉ dày 15 µm (3 A cần khoảng 8,2 mm), nên dòng lớn đi lớp ngoài; vùng In2 chỉ để hỗ trợ.

| Net class | Net | Dòng | Dây min / mặc định | Clearance | Via |
|---|---|---|---|---|---|
| Default | Tín hiệu | < 0,1 A | 0,2 / 0,254 mm | 0,1524 mm | 0,61 / 0,305 mm |
| PWR_3V3 | +3V3 | ≤ 0,15 A | 0,25 / 0,3 mm | 0,1524 mm | 0,61 / 0,305 mm |
| PWR_GND | GND (dây nhánh; dòng chính đi In1) | — | 0,3 / 0,5 mm | 0,1524 mm | 0,61 / 0,305 mm |
| PWR_VBUS | +V_USB 20 V | 3 A | 1,0 / 1,4 mm | 0,2 mm | 0,8 / 0,4 mm |
| PWR_BATT | /BAT+, /P+, /B−, /BMS_N, /BMS_MID | 2,5 A (5 A ngắn hạn) | 1,0 / 1,4 mm | 0,2 mm | 0,8 / 0,4 mm |
| PWR_VSYS | /VSYS | 1,7 A | 0,65 / 0,8 mm | 0,2 mm | 0,8 / 0,4 mm |
| PWR_5V | +5V, /+5V_OUT | 2 A (3 A đỉnh) | **0,5 / 0,6 mm** (2026-12-02, trước 0,8 / 1,4; ở 2 A nóng thêm khoảng 21 / 16 °C) | 0,15 mm | 0,8 / 0,4 mm |
| PWR_SW | /CHG_SW, /CHG_CSP, Net-(D3-A), /BUCK_SW | 1,8–2,3 A đỉnh | 0,8 / 1,2 mm | 0,25 mm | 0,8 / 0,4 mm |

Rule trong `mach-nguon-tich-hop.kicad_dru` (sau khối giới hạn của nhà sản xuất; rule viết sau thắng rule trước):
- **Mép board:** 0,3 mm; riêng vỏ USB-C J1, J4 được 0,2 mm.
- **Độ rộng dây:** từng net class theo bảng trên. Dây nhỏ hơn mức min → DRC báo lỗi.
- **Thắt dây tại pad:** dây nguồn nằm trong courtyard linh kiện được hẹp tới 0,25 mm, để vào được pad nhỏ (SOP-8, 0603, DFN).
- **Dây đo Kelvin:** trong vùng rule `KELVIN_CHG` (quanh R15/U4), các net /CHG_CSP, /P+ được hẹp tới 0,2 mm.
- **Giai đoạn 1 (2026-12-01), dây tham chiếu dòng nhỏ:** hai loại vùng rule mới.
  - `BMS_REF`: phủ khối BMS (x 8–44, y 33–56, tọa độ tính từ góc board). Trong vùng này /B− và /BMS_N được hẹp tới 0,3 mm. Vùng này **thay** `KELVIN_BMS`. Từ Giai đoạn 2, rule này áp cả cho /BAT+: vùng In2 BAT+ đã bỏ, nên các chân dòng nhỏ R22, R25, R31 đi dây F.Cu. Đoạn dòng chính J6.1 → F1.1 cắt qua mép vùng nên vẫn bị kiểm ≥ 1,0 mm.
    - Dải dòng lớn J6.2 → R37 → Q7 → Q8 (y 48,6–53,6) được khoét khỏi vùng, nên vẫn bị kiểm ≥ 1,0 mm.
    - Chừa hai khe nhỏ: x 8–10 (R37.1) và x 14–16 (R37.2), để dây Kelvin ra khỏi pad R37.
  - `VUSB_TAP_A` (chỉ F.Cu): gồm dải R18/R19 (y 66,4–70,6) và hành lang y 70,3–72,1 dưới L1, tới U4.15. `VUSB_TAP_B` (chỉ F.Cu): bao D5.2 → R20. Trong hai vùng này +V_USB được hẹp tới 0,3 mm.
  - Thử 12 trường hợp (KiCad 10.0.7), cả 12 cho đúng kết quả:
    - Bắt lỗi đúng:
      - BMS_N 0,3 mm trên dải dòng lớn;
      - B− 0,3 mm dưới R37, nằm ngoài vùng;
      - +V_USB 0,3 mm ngoài vùng;
      - +V_USB 0,3 mm trên B.Cu, kể cả chỗ nằm trong VUSB_TAP_A (vùng chỉ có F.Cu).
    - Không báo lỗi oan:
      - B− 0,3 mm trong BMS_REF, trên cả F.Cu và B.Cu;
      - +V_USB 0,3 mm trong TAP_A, TAP_B và hành lang.
  - DRC board thật sau Giai đoạn 1: không có lỗi mới.
- **Khoảng cách nút chuyển mạch:** dây và vùng đồng của PWR_SW cách các dây đo ≥ 0,5 mm. Dây đo gồm BMS_VC3–5, CHG_COM1/2/3, Net-(C16-Pad1), CHG_TEMP, BMS_NTC, BMS_TRH, CC1/CC2, CC1_OUT/CC2_OUT, USB_P/N.
- **Via:** mọi via ≥ 0,6/0,3 mm, vành ≥ 0,15 mm. Via net nguồn (VBUS, BATT, 5V, VSYS, SW) ≥ **0,6/0,3 mm** (hạ từ 0,8/0,4 ngày 2026-12-03, theo yêu cầu của người thiết kế; khoảng 0,7–1 A mỗi via). Mỗi đoạn cần số via ≥ dòng (A): 3 A cần ≥ 3–4 via, 2 A cần ≥ 2–3 via. Cột via của bảng net class (0,8/0,4) chỉ là kích thước mặc định khi đặt via mới, không phải mức tối thiểu.
- **Nối vùng đồng:** via nối thẳng vào vùng (solid). Pad xuyên lỗ dùng thermal: chân ≥ 0,5 mm, khe ≥ 0,3 mm. Pad SMD của J1/J4 nối solid.
- **Vùng U1 (CH224Q DFN-10):** clearance 0,15 mm.
- **Giới hạn nhà sản xuất:** dây/khe ≥ 0,09 mm; lỗ via ≥ 0,2 mm; lỗ PTH tới đồng ≥ 0,28 mm.

**Thử rule (2026-12-01):** trên một bản sao board, chèn dây và via cố ý đúng hoặc sai, rồi chạy DRC của KiCad 10.0.7. Cả 13 trường hợp cho đúng kết quả:
- Bắt lỗi đúng: /P+ 0,5 mm; /VSYS 0,5 mm; dây tín hiệu 0,15 mm; /CHG_CSP 0,2 mm ngoài vùng Kelvin; CHG_SW cách CHG_COM1 0,35 mm; via /P+ 0,6/0,3; via 0,5/0,25; via vành 0,125 mm.
- Không báo lỗi oan: /P+ 1,0 mm; /CHG_CSP 0,2 mm trong vùng Kelvin; /VSYS 0,3 mm trong courtyard Q3; via /P+ 0,8/0,4.

Trên board thật, DRC không có lỗi nào do rule mới. Các lỗi còn lại đều do board chưa đi dây:
- 263 chỗ chưa nối;
- 5 vùng In2 chưa có via;
- 5 cảnh báo chữ in lụa sát mép.

---|---|---|---|---|
| Default | Tín hiệu | 0,254 mm (10 mil) | 0,1524 mm (6 mil) | 0,61 / 0,305 mm |
| PWR_VBUS | +V_USB | 1,0 mm | 0,2 mm | 0,8 / 0,4 mm |
| PWR_GND | GND | 0,4 mm | 0,1524 mm | 0,61 / 0,305 mm |
| PWR_3V3 | +3V3 | 0,3 mm | 0,1524 mm | 0,61 / 0,305 mm |

Rule trong `mach-nguon-tich-hop.kicad_dru`:
- Mép board 0,3 mm; riêng J1 được 0,2 mm.
- VBUS: dây tối thiểu 0,3 mm, ưu tiên 1,0 mm; clearance 0,2 mm.
- Via tín hiệu ≥ 0,6/0,3 mm; via VBUS ≥ 0,8/0,4 mm.
- Clearance 0,15 mm trong vùng U1.
- Giới hạn của nhà sản xuất: dây/khe ≥ 0,09 mm, lỗ via ≥ 0,2 mm, lỗ PTH tới đồng ≥ 0,28 mm.

**Cần thêm trước khi đi dây** (đề xuất, chưa đặt):
| Net | Đề xuất |
|---|---|
| VSYS, P+, BAT+, B−, BMS_N, BMS_MID | ≥ 1,5 mm hoặc vùng đồng (đến 5 A) |
| +5V, +5V_OUT | ≥ 1,5 mm hoặc vùng đồng |
| CHG_SW, BUCK_SW | Vùng đồng nhỏ, ngắn |
| CHG_CSP + P+ (tại R15), VC3–VC5, BMS_N | 0,25 mm, đi cặp Kelvin |

---

## 11. Lắp ráp, thứ tự cắm và quy trình thử

### 11.1 Thứ tự cắm
1. Gạt **SW1 = 20 V** (CFG1 ON, CFG2 OFF, CFG3 OFF).
2. Cắm **J5** (dây cân bằng), dây **B− trước**; sau đó cắm **J6** (dây dòng lớn).
3. Cắm adapter USB-C PD vào **J1**. Datasheet CN3703: không cắm pin khi bộ sạc đang chạy, vì có thể có xung dòng.
4. Cắm cáp từ **J4** sang board cảm biến.

### 11.2 Quy trình thử
| Bước | Cách làm | Kỳ vọng |
|---|---|---|
| 1 | Nguồn lab 20 V, giới hạn 0,3 A, **chưa gắn pin**, cấp thẳng vào +V_USB | +3V3 = 3,3 V; +5V_OUT ≈ 4,95 V; DONE nhấp nháy ≈ 10 Hz (báo không có pin) |
| 2 | USB-C PD thật vào J1 | LED lỗi tắt, LED "20V" sáng; +V_USB = 20 V ±5 % |
| 3 | Tải điện tử thay pin ở P+ | CC 1,54 A ±5 %; CV 12,6 V ±1 %; nhỏ giọt 0,23 A khi < 8,4 V |
| 4 | Bộ giả lập 3 cell (3 nguồn nối tiếp) ở J5/J6 | Quá nạp 4,30 V (sau 1 s), quá xả 2,50 V, cân bằng ≥ 4,12 V |
| 5 | Tải 5 A, rồi ngắn mạch P+–P− qua công tắc | OC1 ngắt sau ≈ 0,2 s; ngắn mạch ngắt trong 100–600 µs |
| 6 | Tải 5 V từ 0 lên 2 A, đo bằng que đo có lò xo mass ngắn sát C31 | Gợn < 5 mV p-p; áp 4,9–5,0 V |
| 7 | Rút/cắm adapter khi tải 1–2 A | +5V_OUT không sụt quá 5 % (power path chuyển nguồn) |
| 8 | Pin thật, có cầu chì, sạc lần đầu có người theo dõi | Nhiệt độ L1, U5, R37 < 60 °C |

---

## 12. Danh sách linh kiện chính

| Ref | Linh kiện | Footprint | Ghi chú |
|---|---|---|---|
| U1 | CH224Q | DFN-10 2 × 2 (WSON) | PD sink controller |
| U2 | TPS70933DBVR | SOT-23-5 | LDO 3,3 V, 30 V |
| U3 | MC14051BDR2G | SOIC-16 | Mux LED báo áp |
| U4 | CN3703 | TSSOP-16 | Bộ sạc 3S |
| U5 | LM2596S-5.0 | TO-263-5 | Buck 5 V / 3 A |
| U6 | BM3451VJDC-T28A | TSSOP-28 | Bảo vệ 3S có cân bằng |
| Q2, Q3 | AO4459 | SO-8 | P-MOSFET −30 V |
| Q7, Q8 | AO4406A | SO-8 | N-MOSFET 30 V |
| Q4–Q6 | 2N7002 | SOT-23 | FET cân bằng |
| L1 / L2 / L3 | 33 µH 2,5 A / 47 µH 3,5 A / 2,2 µH 3,5 A | 12 × 12 / 12 × 12 / SRN6045 | |
| D3, D4, D5 / D6 / D7 | SS34 / SK54 / SMAJ6.0A | SMA / SMC / SMA | |
| R15 / R37 | 0,13 Ω 1 % 0,75 W / 20 mΩ 1 W | 2010 / 2512 | Đo dòng sạc / Rsense BMS |
| C18 / C20 / C30 | 470 µF 35 V / 330 µF 35 V / 100 µF 10 V polymer | Điện phân 10 × 10,5 / 8 × 10,5 / tantalum 3528 | |
| J1 / J4 | USB-C 16 chân (vào) / USB-C 6 chân (ra) | HRO TYPE-C-31-M-12 / GCT USB4125 | |
| J5 / J6 / J2 | JST XH-4P / cầu đấu 5,08 mm / cầu đấu 5,08 mm | | Cân bằng / pin / VBUS thô |
| F1 | Cầu chì 5 A, ≥ 24 V | 1812 | |
| MH1–MH6 | Lỗ M2.5 có pad | DIN965_Pad | |

- Các R/C còn lại dùng cỡ **0805** (đổi từ 0603 ngày 2026-12-02, xem `design/doi-0603-sang-0805.md`). Riêng D1/D2 (TVS USB) giữ 0603 vì kho của fab không có TVS 0805 phù hợp.
- BOM đầy đủ: `mfg/bom/mach-nguon-tich-hop_bom.csv` (có cột DNP) và `mach-nguon-tich-hop_bom_lap-rap.csv` (chỉ linh kiện cần hàn).
- Linh kiện không lắp (DNP): R3, R7, R8, R9, J3. J3 dùng footprint chân cắm xuyên lỗ `PinHeader_1x03_P2.54mm_Horizontal` (header cong 90°, mặt dưới, chân ở x 32,36/34,90/37,44 – y 20,7, thân hướng lên mép trên), đổi từ bản SMD ngày 2026-12-01.

---

## 13. Lưu ý, giới hạn và việc còn mở

1. **SW1 phải ở 20 V.** Ở 5–12 V pin không đầy; ở 28 V vượt dải làm việc của CN3703.
2. **Adapter PD phải có mức 20 V, ≥ 2,25 A.** Nếu adapter không có mức 20 V: LED lỗi sáng, không sạc, mạch chạy bằng pin.
3. **USB-C ra luôn có VBUS** → chỉ nối sang thiết bị nhận nguồn.
4. **NTC RT1/RT2 đang đặt trên board** → đo nhiệt độ board. Muốn bảo vệ nhiệt cho pin thì đưa NTC ra khối pin bằng dây.
5. **C13/C14 (10 µF / 25 V)** nay là cỡ 0805 (trước là 0603). Ở 12,6 V còn khoảng 4–6 µF mỗi tụ, tùy hãng (trước khoảng 3–4 µF). Dùng 1206 thì sẽ tốt hơn nữa.
6. **Tụ cell và CVCC của BM3451:** datasheet ghi "chịu > 50 V". Bản thiết kế dùng 50 V (pin chỉ 12,6 V). Muốn đúng nguyên văn thì dùng 100 V.
7. ✅ Đã đối chiếu CH224Q với [DS:CH224] V2.0 (mục 3.1, 3.5). ❓ Datasheet không ghi CH224Q làm gì khi adapter không có mức 20 V. Dự kiến: không đạt áp nên PG = 1, LED lỗi sáng; cần thử thực tế với adapter chỉ có 5/9/15 V.
8. ❓ **Chiều cao trụ đồng khi xếp chồng** phụ thuộc chiều cao thật của J2/J6.
9. **Việc tiếp theo:** Giai đoạn 0–3 đã xong. Giai đoạn 3 (2026-12-01) đi các vòng dòng xung và đường dòng BMS trên F.Cu, không dùng via; xoay C10/C11 180° (chi tiết ở `design/di-day-vong-dong-xung.md`). Sau đó DRC còn 0 lỗi; số chỗ chưa nối từ 263 giảm còn 237. Tiếp theo là Giai đoạn 4: đường nguồn chính và via. Sau đó đặt via nối các vùng In2, đi dây theo net class (mục 10.4), đổ đồng, via tản nhiệt cho U5/D6/L2/Q7/Q8, chạy DRC theo giới hạn nhà sản xuất, xuất Gerber.
