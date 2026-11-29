# Kế hoạch tích hợp sạc pin 3S: CN3703 + BM3451 + LM2596 vào mạch nguồn

> Phiên bản 2 · 2026-11-29 · Nguồn: `PCB/CN3703.PDF` (Consonance Rev.1.2), `PCB/bm3451-bms-datasheet.pdf` (BYD WI-D06-J-0036 Rev.A/1), `PCB/lm2596.pdf` (TI SNVS124G), schematic/PCB hiện tại của project.
> Linh kiện do bạn tự mua, nên kế hoạch này **không** ràng buộc theo kho của nhà sản xuất mạch.
> Ký hiệu: ✅ ổn · ⚠️ cần chú ý · ❌ không đạt · ❓ cần kiểm chứng khi chọn linh kiện.

---

## 1. Kết luận

| Câu hỏi | Trả lời |
|---|---|
| Thêm CN3703 có giải quyết được việc sạc không? | ✅ Có. CN3703 là bộ sạc CC/CV dạng buck (PWM 300 kHz), sạc trọn 3 giai đoạn: nhỏ giọt → dòng hằng → áp hằng 12,6 V ±1 %, rồi ngắt và tự sạc lại khi pin < 12 V. Đây chính là phần mà BM3451 không làm được. |
| Đầu vào **12 V cố định** có dùng được với CN3703 không? | ❌ **Không sạc đầy được.** CN3703 chỉ hạ áp: duty tối đa 94 %, cộng sụt áp qua diode D1, MOSFET, điện trở cảm biến dòng (RCS) và cuộn cảm. Ngoài ra IC tự vào chế độ ngủ khi VCC − VBAT < 0,32–0,52 V (bảng đặc tính, mục Sleep Mode). Với VCC = 12 V, pin chỉ lên tới khoảng **10,5–11 V (≈ 3,6 V/cell, khoảng 30–50 % dung lượng)** ❓. |
| Vậy cần đầu vào bao nhiêu? | **≥ 15 V**, khuyên dùng **19–20 V**: 12,6 V / 0,94 + 0,4 V (D1) + khoảng 0,3 V (sụt trên MOSFET, RCS, L) ≈ 14,1 V. Datasheet cũng đo đặc tính ở VCC = 15 V. Giới hạn trên: VCC ≤ 28 V. |
| Nguồn 20 V lấy từ đâu cho gọn? | **Dùng lại chính CH224Q trên board hiện tại**, đặt cố định ở **20 V** (CFG1 = 0, CFG2 = 1, CFG3 = 1). Đầu vào vẫn là USB-C, chỉ cần adapter PD có mức 20 V (≥ 30 W). Nếu bạn muốn dùng jack DC thì chọn adapter 19 V. |
| BM3451, LM2596 giữ nguyên như kế hoạch trước? | ✅ Giữ, có thêm một mạch **power path** để khi cắm sạc thì LM2596 lấy điện từ đầu vào, không lấy qua pin (xem mục 4.4). |

---

## 2. Sơ đồ khối mới

```
 USB-C (J1) ──► CH224Q (U1) cố định 20 V ──► VIN_20V
                                              │
          ┌───────────────────────────────────┼───────────────────────────┐
          │                                   │                           │
          ▼                                   ▼                           ▼
   TPS70933 → +3V3                 [A] CN3703 sạc CC/CV 12,6 V    [D] Power path (OR nguồn)
   (logic, LED như cũ)                       │ CHG_OUT                    │
                                             ▼                           │
                                 P+ ◄────────┘                           │
                                 │   [B] Pin 3S + BM3451 (bảo vệ,        │
                                 │       cân bằng, NTC)                  │
                                 │   P− = GND hệ thống                   │
                                 └──────────────► [D] ◄──────────────────┘
                                                   │ VSYS (7,5–20 V)
                                                   ▼
                                           [C] LM2596S-5.0 ──► +5V (≤ 2 A) ──► J2 / board cảm biến
```

- Mọi khối dùng chung **GND hệ thống = P−**. B− chỉ tồn tại bên trong khối [B].
- Khi cắm adapter: CN3703 sạc pin, LM2596 lấy điện từ VIN_20V.
- Khi rút adapter: LM2596 tự chuyển sang lấy điện từ pin (P+).

---

## 3. Những gì giữ, bỏ hoặc sửa trên board hiện tại

| Khối hiện có | Xử lý |
|---|---|
| J1 USB-C, D1/D2 ESD, C1/C2 | Giữ. |
| U1 CH224Q | Giữ, **cố định 20 V**: CFG1 nối GND, CFG2/CFG3 giữ điện trở kéo lên 10 kΩ (R5, R6). Bỏ SW1. Có thể chừa pad SW1 hoặc điện trở 0 Ω để thử nghiệm. |
| U2 TPS70933 → +3V3 | Giữ. VIN 20 V < 30 V ✅. Tổn hao khoảng (20 − 3,3) × 5 mA ≈ 0,08 W ✅. |
| LED lỗi (Q1, LED1) | Giữ: báo adapter không cấp được 20 V. |
| U3 MC14051 + LED2–6 (báo 5/9/12/20/28 V) | **Bỏ**, vì đã cố định 20 V. Thay bằng 2 LED trạng thái sạc CHRG/DONE của CN3703. |
| J2 cầu đấu ra VBUS | **Đổi chức năng** thành ngõ ra **+5V** (sau LM2596). Thêm connector pin riêng. |
| Kích thước 45,72 × 33,02 mm | ⚠️ **Phải tăng**, ước khoảng **75 × 55 mm** ❓ (mục 6). |

---

## 4. Thiết kế từng khối

### 4.1 [A] Bộ sạc CN3703 (theo Figure 1 của datasheet)

Giả định pin 3S 18650 khoảng 2500 mAh. Dòng sạc mục tiêu khoảng 0,6 C ≈ **1,5 A** ❓. Nếu đổi dòng sạc thì tính lại RCS, L và MOSFET theo công thức bên dưới.

| Linh kiện | Giá trị | Tính / nguồn |
|---|---|---|
| U4 | CN3703 (TSSOP-16) | |
| RCS (CSP–BAT) | **0,13 Ω**, 1 %, 1206 ≥ 0,5 W | ICH = 200 mV / RCS = 1,54 A; P = 0,2 × 1,54 ≈ 0,31 W. Đi dây Kelvin (mục PCB Layout 6–7 của datasheet). |
| Dòng nhỏ giọt | 15 % × ICH ≈ 0,23 A khi VBAT < 8,4 V | Datasheet. |
| R_EOC (EOC → GND) | **0 Ω** (nối thẳng GND) | IEOC = 1,278 × (14350 + Rext) / (RCS × 10⁶) = 0,141 A (9,2 % ICH). Rext ≤ 100 kΩ. |
| L | **33 µH**, Isat ≥ 2,5 A, DCR ≤ 60 mΩ | Bảng 2: 1–2 A, VCC ≥ 20 V → 30–40 µH. Kiểm tra gợn: ΔIL = (VCC − VBAT) · VBAT / (VCC · f · L). Lớn nhất ở VBAT = 10 V: (20 − 10) × 10 / (20 × 300 k × 33 µ) ≈ **0,51 A** ≈ 0,33 × ICH ✅ (mục tiêu 0,4 × ICH). |
| M1 (P-MOSFET) | **AO4459** (−30 V, SO-8), hoặc tương đương: logic level, VDS ≤ −30 V | Gate swing 6,5 V nên bắt buộc logic level; DRV kẹp VCC − 8 V. Pd = VBAT/VCC × Rds(on) × ICH² × (1 + 0,005 dT) ≈ 12,6/20 × 0,05 × 1,54² × 1,25 ≈ **0,09 W** ✅. |
| D1 (chặn dòng ngược pin → VCC), D2 (diode bắt) | Schottky **SS34** (40 V, 3 A, SMA) | Dòng ≥ ICH, áp ≥ VCC max (20 V + dư). |
| C1 (VCC) | 2 × 10 µF / 50 V X7R 1210 + **20 kΩ** song song | Irms ≈ ½ ICH = 0,77 A. Điện trở 20 kΩ xả dòng rò qua D1 khi ngủ (mục "About Battery Current In Sleep Mode"); tổn hao 20² / 20 k = 20 mW. |
| C6 (ngõ ra, tại BAT) | 2 × 10 µF / 25 V X7R 1206 | Datasheet: 10 µF gốm. Nhân đôi để bù suy giảm điện dung theo áp DC ở 12,6 V. |
| C5 (VG–VCC) | 100 nF / 16 V | Theo datasheet. Tụ nằm giữa VCC và VG, chênh áp ≤ 8 V. |
| Bù vòng điều khiển | COM1: 470 pF; COM2: 120 Ω nối tiếp 220 nF; COM3: 100 nF → về **GND tương tự** của IC | Theo datasheet. |
| test | Nối GND | |
| TEMP | NTC 10 kΩ B3435 gắn trên khối pin (cửa sổ cho phép sạc 0–50 °C), hoặc 10 kΩ cố định nếu không dùng | |
| CHRG / DONE | LED đỏ / xanh, mỗi LED có điện trở **6,8 kΩ lên VIN_20V** (khoảng 2,6 mA) | Chân chịu 30 V, dòng hút 7–18 mA. |
| Tắt sạc chủ động (tùy chọn) | N-MOSFET kéo chân TEMP xuống GND (Figure 3), điều khiển từ PG của CH224Q hoặc từ GPIO của ESP32 | Khi adapter không lên 20 V, VCC = 5 V < VBAT nên CN3703 tự ngủ. Mạch này chỉ là lớp bảo vệ thêm. |

⚠️ Datasheet ghi: **không nên cắm pin vào khi bộ sạc đang chạy**, vì có thể có dòng xung lớn. Nên ghi thứ tự cắm trên silk: pin trước, adapter sau.

### 4.2 [B] Bảo vệ pin BM3451 (giữ từ kế hoạch v1, theo Figure 6(c))

| Hạng mục | Giá trị |
|---|---|
| Mã | **BM3451VJDC-T28A**: quá nạp 4,30 V / nhả 4,20 V; quá xả 2,50 V / nhả 2,70 V; cân bằng từ 4,12 V. Mức 4,30 V cao hơn mức CV 4,20 V của CN3703, nên không ngắt nhầm. |
| Chọn 3 cell | SET = GND; **VC1 = VC2 = GND**; ba cell nối vào VC3, VC4, VC5. |
| Nguồn IC | RVCC 1 kΩ; CVCC 10 µF ≥ 50 V. |
| Lọc chân cell | R1–R5 1 kΩ; C1–C5 1 µF ≥ 50 V. |
| Tụ trễ | COV = COVD = COC1 = COC2 = 0,1 µF → TOV = TOVD = 1 s, TOC1 = 0,2 s, TOC2 = 20 ms. |
| Rsense | **20 mΩ** 2512 1 W, đi dây Kelvin (bảng 6: 1–20 mΩ; bản đầu 25 mΩ nằm ngoài dải nên đã sửa). Ngưỡng: quá dòng xả OC1 5 A; OC2 20 A; ngắn mạch 40 A; quá dòng sạc 5 A (> ICH 1,54 A của CN3703 ✅). |
| MOSFET | 2 × N-MOSFET mắc ngược (chung source) ở P−: ≥ 30 V, VGS ±20 V, Rds(on) cho ở VGS = 4,5 V vì DO chỉ cao bằng áp pin, thấp nhất khoảng 7,5 V ❓. |
| CO / DO / VM | RCO 10 MΩ, RS 10 MΩ, RDO 2 kΩ, RVM 220 kΩ. R6, R7 (DOIN, COIN) 1 MΩ kéo lên VCC. |
| Nhiệt độ | NTC 10 kΩ (103AT) + RTRH 7 kΩ → ngắt sạc 55 °C, ngắt xả 75 °C. Có thể dùng chung khối NTC với CN3703, nhưng là **hai thermistor riêng** ❓. |
| Cân bằng | RB 4,7 MΩ + N-MOSFET + điện trở xả **100 Ω ≥ 0,25 W** (khoảng 41 mA). Nếu dùng 47 Ω (88 mA) thì điện trở phải ≥ 0,5 W. |
| Connector pin | JST XH 4 chân (B−, B1, B2, B+) cho dây cân bằng + XT30 (hoặc cầu đấu 5,08 mm) cho dây dòng chính. Cầu chì **5 A** sát B+. |

⚠️ Datasheet BM3451 mục 8: chân GND của IC **không được hở** với pin. Khi lắp, cắm dây B− trước.

### 4.3 [C] Hạ áp LM2596S-5.0 (giữ từ kế hoạch v1, theo bảng 9-3 của datasheet)

| Linh kiện | Giá trị | Ghi chú |
|---|---|---|
| U5 | LM2596S-5.0 (TO-263-5) | Đảm bảo 5 V ±4 % khi Vin = 7–40 V; VSYS 7,5–20 V nằm trong dải ✅. |
| Cin | **470 µF / 35 V** điện phân low-ESR + 1 µF gốm | **Đổi từ 25 V lên 35 V** vì VSYS có thể lên 20 V (định mức ≥ 1,5 × 20 = 30 V). Irms ≥ 1 A. |
| L | **33 µH** (bảng 9-3 ghi L40 ở 5 V / 3 A, Vin max 15 V); với Vin 20 V có thể chọn **47 µH** (L39) ❓; Isat ≥ 3,5 A | Bảng 9-3: Vin max 40 V → 47 µH. Chọn 47 µH cho dải 7,5–20 V. |
| Cout | **330 µF / 35 V** điện phân low-ESR (≤ 820 µF) | |
| D | Schottky **SS54 / SK54** (40 V, 5 A) | Chịu được ngắn mạch đầu ra liên tục (bảng 9-4). |
| ON/OFF | GND | |
| Tải thiết kế | **2 A liên tục** (đỉnh 3 A) | IC tổn hao khoảng 1,3 W ở 2 A; cần khoảng 6 cm² đồng và via tản nhiệt xuống In1/In2. |

### 4.4 [D] Power path: OR nguồn cho LM2596

Không có power path, dòng tải (khoảng 0,2–0,4 A từ pin) cộng thêm vào dòng sạc, nên CN3703 không bao giờ xuống dưới IEOC 0,14 A để ngắt. Pin bị giữ ở 12,6 V liên tục, giảm tuổi thọ cell.

Mạch đề xuất (kiểu "load sharing" phổ biến):

| Nhánh | Linh kiện |
|---|---|
| VIN_20V → VSYS | Schottky **SS34** (sụt khoảng 0,4 V) |
| P+ → VSYS | **P-MOSFET** (≥ 30 V, ví dụ AO3401A loại −30 V hoặc AO4459), source ở VSYS, drain ở P+ (đúng hướng diode thân để có điện khi khởi động) ❓ kiểm lại cực tính khi vẽ |
| Gate của P-MOSFET | Nối VIN_20V qua 10 kΩ, kéo xuống GND bằng 100 kΩ. Có adapter thì VG ≈ 18 V > VS → MOSFET tắt, tải lấy từ adapter. Không có adapter thì gate ở 0 V → MOSFET dẫn, tải lấy từ pin, sụt áp chỉ bằng Rds(on) × I. |

✅ Khi chạy pin, LM2596 nhận khoảng VBAT − 0,05 V, đủ khi pin xuống tới 7,5 V.
⚠️ Ở thời điểm chuyển nguồn, Cin 470 µF đủ giữ áp. Cần thử thực tế khi rút/cắm adapter lúc ESP32 đang phát Wi-Fi.

---

## 5. Kiểm tra tổng thể

| Mục | Kết quả |
|---|---|
| Áp làm việc của từng IC | CH224Q (VBUS, VHV ≤ 28 V EPR; 20 V ✅) · TPS70933 (≤ 30 V ✅) · CN3703 (7,5–28 V ✅) · BM3451 (VCC 5–30 V, pin 7,5–12,9 V ✅) · LM2596 (≤ 40 V ✅). |
| Phối hợp ngưỡng | CV của CN3703 12,6 V (4,20 V/cell) < quá nạp BM3451 4,30 V/cell ✅. Quá áp của CN3703 = 1,08 × 12,6 = 13,6 V, là lớp bảo vệ thứ hai ✅. Ngưỡng nhỏ giọt CN3703 8,4 V > ngắt xả BM3451 7,5 V ✅. |
| Phối hợp dòng | ICH 1,54 A < quá dòng sạc BM3451 5 A ✅. Dòng xả lớn nhất khoảng 5 V × 3 A / 0,8 / 7,5 V ≈ 2,5 A < OC1 5 A ✅. |
| Công suất đầu vào | Sạc 12,6 × 1,54 / 0,9 ≈ 21,6 W + tải 5 V / 2 A / 0,8 ≈ 12,5 W → **khoảng 34 W ở 20 V (1,7 A)**. Adapter PD **≥ 45 W** (20 V / 2,25 A) ✅. Nếu dùng adapter 30 W thì phải giảm ICH xuống khoảng 1 A (RCS 0,2 Ω). |
| Mass | Toàn hệ thống dùng P−. Không nối B− ra ngoài khối BMS, kể cả qua cáp USB của ESP32 khi nạp code ⚠️. |
| Rủi ro còn lại | ❓ Ngưỡng ngủ VSLP của CN3703 và mạch power path cần thử thực tế. ❓ Kiểm tra CH224Q thật sự đặt cố định 20 V khi bỏ SW1 (theo bảng chọn áp trên schematic). |

---

## 6. Ảnh hưởng tới PCB

- **Kích thước** khoảng 75 × 55 mm ❓, vẫn 4 lớp. In1/In2 là GND (P−).
- **Bố trí từ trái sang phải theo dòng năng lượng:** USB-C + CH224Q → CN3703 (MOSFET, D1/D2, L, RCS) → power path → LM2596 (Cin, L, D, Cout) → J2 +5V. Khối BMS (BM3451, MOSFET, Rsense, cân bằng, connector pin) đặt ở mép dưới, gần connector pin.
- **Net class mới:**

  | Net class | Net | Dây | Clearance |
  |---|---|---|---|
  | PWR_VIN | VIN_20V, VBUS | 1,0 mm | 0,2 mm |
  | PWR_BAT | P+, B+, B−, CHG_OUT, VSYS | 1,5 mm hoặc vùng đồng | 0,2 mm |
  | PWR_5V | +5V | 1,5 mm hoặc vùng đồng | 0,2 mm |
  | SENSE | CSP/BAT của CN3703, VC3–VC5, Rsense | 0,25 mm, đi thành cặp Kelvin | |
  | SW nodes | Nút chuyển mạch của CN3703 và LM2596 | vùng đồng nhỏ, tránh xa các net SENSE | |

  Thêm vào `.kicad_dru` các rule tương ứng (độ rộng tối thiểu cho dòng 2–4 A, khoảng cách giữa SW và SENSE).
- **Layout theo hai datasheet:**
  - CN3703 mục "PCB Layout Considerations" (1)–(7): vòng Cin → MOSFET → D1/D2 ngắn; GND tương tự và GND công suất về GND hệ thống riêng rẽ; RCS sát cuộn cảm, đi Kelvin.
  - LM2596 mục 9.4: dây dòng lớn ngắn và rộng.

---

## 7. Các bước thực hiện (đề xuất)

1. **Chốt thông số với bạn** (mục 8): pin, dòng sạc, nguồn vào 20 V USB-C hay 19 V DC, tải 5 V.
2. **Schematic:** thêm 4 khối [A]–[D] vào `mach-nguon-tich-hop.kicad_sch`; sửa CH224Q sang cố định 20 V; bỏ khối mux LED.
   - Tạo symbol: CN3703, BM3451 (TSSOP-28), LM2596 (TO-263-5).
   - Tạo footprint: TSSOP-16, TSSOP-28, TO-263-5, SO-8, SMA, cuộn cảm công suất.
   - Chạy ERC; đối chiếu netlist với Figure 1 (CN3703), Figure 6(c) (BM3451), Figure 9-13 (LM2596).
3. **PCB:** đổi biên dạng board, floorplan theo mục 6, net class/rule, đi dây, vùng đồng, via tản nhiệt; chạy DRC; xuất file ở định dạng KiCad 10.0.
4. **Thử nghiệm theo thứ tự an toàn:**
   1. Nguồn lab 20 V có giới hạn dòng, **chưa gắn pin**: đo +3V3, +5V; CN3703 không có pin thì chân DONE nhấp nháy khoảng 10 Hz (đúng mô tả trong datasheet).
   2. Gắn tải điện tử hoặc tụ lớn thay pin: đo CC 1,54 A, CV 12,6 V, ngưỡng nhỏ giọt 8,4 V.
   3. Dùng bộ giả lập 3 cell để thử ngưỡng của BM3451 (4,30 / 2,50 / 4,12 V, quá dòng 4 A, ngắn mạch).
   4. Thử power path: rút/cắm adapter khi tải 5 V đang 1–2 A.
   5. Cuối cùng mới gắn pin thật, có cầu chì, sạc lần đầu khi có người theo dõi nhiệt độ.

---

## 8. Cần bạn xác nhận trước khi vẽ

1. Nguồn vào: **USB-C PD 20 V** (dùng lại CH224Q, khuyên dùng) hay **jack DC 19 V**? Nếu vẫn muốn 12 V thì pin chỉ sạc được khoảng 30–50 %, như đã giải thích ở mục 1.
2. Pin: loại cell, dung lượng (mAh). Con số này quyết định dòng sạc; mặc định đang là 1,5 A.
3. Tải 5 V lớn nhất thực tế? Mặc định thiết kế 2 A.
4. Có giữ connector I2C J3 của CH224Q và LED lỗi không?
5. Kích thước board hoặc vỏ hộp tối đa?
