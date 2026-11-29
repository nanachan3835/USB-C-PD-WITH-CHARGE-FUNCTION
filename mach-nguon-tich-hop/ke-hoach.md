# Kế hoạch thiết kế lại mạch nguồn: 12 V → pin 3S (BM3451) → LM2596 → 5 V

> Ngày: 2026-11-29 · Nguồn: `PCB/bm3451-bms-datasheet.pdf` (BYD WI-D06-J-0036 Rev.A/1), `PCB/lm2596.pdf` (TI SNVS124G, 03/2023), tồn kho của nhà sản xuất (tra ngày 2026-11-28).
> Ký hiệu: ✅ đúng · ⚠️ cần sửa/chú ý · ❌ sai, phải đổi · ❓ chưa chắc, cần kiểm chứng.

---

## 1. Kế hoạch ban đầu (theo yêu cầu)

```
Adapter 12 V cố định ──► pin 3S Li-ion (bảo vệ bằng BM3451) ──► LM2596-5.0 ──► 5 V cho board cảm biến
```

## 2. Kết luận nhanh

| Khối | Đánh giá | Lý do ngắn |
|---|---|---|
| 12 V nối thẳng để "sạc" pin 3S | ❌ | BM3451 **không phải IC sạc**: không có dòng sạc hằng (CC) và áp sạc hằng (CV). 12 V < 12,6 V (pin 3S đầy) nên pin không bao giờ đầy, và dòng nạp ban đầu không bị giới hạn. |
| BM3451 bảo vệ pin 3S | ✅ (có điều kiện) | Đúng chức năng: quá nạp, quá xả, quá dòng, ngắn mạch, nhiệt độ, cân bằng cell. Cấu hình 3 cell: SET nối GND. **Nhưng** nhà sản xuất không có BM3451 trong kho. |
| LM2596-5.0 hạ áp từ pin 3S xuống 5 V | ✅ | Bản 5 V được đảm bảo ở Vin 7–40 V. Dải áp pin 3S (7,5–12,6 V) nằm trong đó. Hiệu suất khoảng 80 % ở 12 V / 3 A. |
| Board hiện tại 45,72 × 33,02 mm | ⚠️ | Không đủ chỗ cho TO-263, cuộn cảm 33 µH, tụ điện phân, IC sạc, BM3451 TSSOP-28, MOSFET và connector pin. |

Chuỗi 12 V → BM3451 → LM2596 **không dùng được như đang viết**. Phải thêm một **IC sạc CC/CV cho 3S** giữa nguồn vào và pin, và áp vào phải **cao hơn 12,6 V** (khuyên dùng 15–20 V). Xem mục 4.

---

## 3. Kiểm tra chi tiết

### 3.1 Vì sao 12 V nối thẳng vào pin 3S là sai ❌

- **Pin 3S Li-ion:**
  - Đầy: 3 × 4,20 V = **12,6 V**.
  - Danh định: 11,1 V.
  - Ngắt xả: 7,5 V với BM3451VJDC (2,5 V/cell), hoặc 8,4 V với BM3451SMDC (2,8 V/cell).
- **Pin không bao giờ đầy:** nguồn 12,0 V chỉ nạp được tới khoảng 4,0 V/cell, tức khoảng 70–80 % dung lượng ❓ (tùy loại cell). Sai số adapter thường là ±5 %, nên mức thật có thể chỉ 11,4 V.
- **Dòng nạp ban đầu không bị giới hạn.** Ví dụ pin đang ở 10,5 V:
  - Điện trở cả mạch ≈ 3 × 30 mΩ (cell) + 2 × 10 mΩ (MOSFET) + 25 mΩ (Rsense) + khoảng 50 mΩ dây ≈ 0,19 Ω.
  - I ≈ (12 − 10,5) / 0,19 ≈ **8 A**.
  - Hậu quả: adapter quá tải hoặc tự ngắt (hiccup), cell bị nạp vượt dòng cho phép.
- **BM3451 chỉ ngắt, không giới hạn dòng:**
  - Khi điện áp trên Rsense ≤ VOVCC (−0,1 V), BM3451 tắt MOSFET sạc sau TOVCC = 10–30 ms (datasheet mục 5 "Charge Overcurrent").
  - Trạng thái này **chỉ nhả khi rút sạc ra**, nên với nguồn 12 V nối thẳng, việc sạc sẽ dừng hẳn.
- **BM3451 không có chức năng sạc:** sơ đồ khối và mục "Function Description" chỉ có giám sát và đóng/ngắt MOSFET CO/DO. Không có khối điều khiển dòng hay áp nạp.

### 3.2 BM3451: cấu hình cho 3S ✅

Theo datasheet Hình 6(c) (3 cell, có cân bằng) và Bảng 6:

| Hạng mục | Giá trị | Ghi chú |
|---|---|---|
| Biến thể | **BM3451VJDC-T28A** (TSSOP-28, có chân BAL) | Quá nạp 4,30 V / nhả 4,20 V; quá xả 2,50 V / nhả 2,70 V; cân bằng từ 4,12 V. Bản SMDC (4,225 V) quá sát 4,20 V, cộng sai số của bộ sạc dễ ngắt nhầm ⚠️. |
| Chọn số cell | SET = GND, **VC1 = VC2 = GND** | Ba cell nối vào VC3–VC5 (V3, V4, V5 trong hình), Chart 5. |
| Nguồn IC | VCC qua RVCC 1 kΩ, CVCC 10 µF ≥ 50 V | VCC từ 5 đến 30 V; pin 3S nằm trong dải. |
| Lọc chân cell | R1–R5 = 1 kΩ, C1–C5 = 1 µF ≥ 50 V | |
| Tụ trễ | COV = COVD = COC1 = COC2 = 0,1 µF | TOV = TOVD = 10⁷ × C = **1 s**; TOC1 = 2·10⁶ × C = **0,2 s**; TOC2 = 2·10⁵ × C = **20 ms**. |
| Rsense | **25 mΩ**, 2512, 1 W, đo Kelvin | Ngưỡng: OC1 = 0,1 V / 25 mΩ = **4 A** (±15 %); OC2 = 0,4 V → 16 A; ngắn mạch = 0,8 V → 32 A (300 µs); quá dòng sạc = 0,1 V → **4 A**. Công suất ở 2,5 A: 0,16 W. Datasheet cho phép 1–20 mΩ (Bảng 6) và 0,1–20 mΩ (Bảng 7); 25 mΩ hơi vượt Bảng 6 nên cần đối chiếu ❓. Nếu muốn giữ đúng bảng thì dùng 20 mΩ (OC1 = 5 A, quá dòng sạc = 5 A). |
| MOSFET | 2 × N-MOSFET mắc ngược (chung source) ở cực âm P− | Chịu ≥ 30 V, VGS(max) ±20 V. Rds(on) phải được cho ở **VGS = 4,5 V**, vì khi pin còn 7,5 V thì DO chỉ đạt khoảng 7,5 V (CO/DO tối đa 12 V) ❓ (chọn mã cụ thể sau). |
| CO / DO / VM | RCO = 10 MΩ, RS = 10 MΩ, RDO = 2 kΩ, RVM = 220 kΩ | CO là ngõ open-drain, cần RCO kéo xuống. |
| DOIN / COIN | R6, R7 = 1 MΩ kéo lên VCC | Theo Hình 6(c), vì dùng 1 chip. |
| Nhiệt độ | NTC 10 kΩ (103AT), RTRH = 2 × RNTC(55 °C) ≈ **7 kΩ** | Ngắt sạc ở 55 °C (trễ 5 °C), ngắt xả ở 75 °C (trễ 15 °C). |
| Cân bằng | RB = 4,7 MΩ, MOSFET xả + R10–R12 | Với 47 Ω: dòng xả ≈ 4,12 / 47 ≈ 88 mA, P ≈ 0,36 W, nên phải dùng điện trở **≥ 0,5 W** (2010/2512). Hoặc dùng 100 Ω: 41 mA, 0,17 W. ⚠️ |

⚠️ **Hệ quả về mass:** BM3451 đóng/ngắt ở cực âm. Mass của toàn hệ thống là **P−**, không phải B−. Âm của adapter/bộ sạc, GND của LM2596 và GND của board cảm biến đều phải nối vào P−. B− chỉ tồn tại trong khối bảo vệ (từ cell qua Rsense đến MOSFET). Không được nối B− với P− ở bất kỳ chỗ nào khác, kể cả qua vỏ hay qua cáp USB nối máy tính khi nạp code.

⚠️ **Nguồn hàng:** nhà sản xuất **không có BM3451** (tìm theo tên và tra tồn kho trực tiếp đều cho 0 kết quả). Có hai cách:
- Tự mua BM3451 rồi hàn tay sau.
- Đổi sang IC có trong kho:
  - **SLM8254AAV** (C7541669, TSSOP-16, 3–4 cell, quá nạp 4,25 V, không có cân bằng, khoảng 0,33 USD).
  - **BQ7790509PWR** (C2866527, TSSOP-20, 3–5 cell, có NTC, không có cân bằng).

### 3.3 LM2596-5.0: hạ áp pin xuống 5 V ✅

| Hạng mục | Giá trị | Nguồn / tính |
|---|---|---|
| Dải Vin bản 5 V | 7–40 V (VOUT 4,8–5,2 V ở 25 °C) | Datasheet 7.6. Pin 7,5–12,6 V nằm trong dải ✅. |
| Áp vào tối đa | 45 V (abs), 40 V (vận hành) | Dư nhiều. |
| Cuộn cảm | **33 µH**, mã L40, Isat ≥ 3,5 A | Bảng 9-3: 5 V, 3 A, Vin max 15 V. |
| Tụ ra | **330 µF / 35 V điện phân low-ESR**, hoặc 220 µF / 10 V tantalum | Bảng 9-3. Không vượt 820 µF; không dùng tụ ESR quá thấp vì vòng hồi tiếp có thể dao động. |
| Tụ vào | **470 µF / 25 V** điện phân low-ESR, Irms ≥ ½ Iload | Áp định mức ≥ 1,5 × 12,6 V ≈ 19 V. Tránh chỉ dùng tụ gốm vì gây dao động tắt dần ở chân VIN. |
| Diode bắt | Schottky ≥ 3 A, VR ≥ 1,25 × 12,6 V ≈ 16 V | SS34/SK34 (40 V, 3 A). Nếu cần chịu ngắn mạch ra liên tục thì dùng SK54/1N5824 (5 A), Bảng 9-4. |
| ON/OFF | Nối GND | Bật thường trực. |
| Mã có trong kho | LM2596S-5.0/TR (HGSEMI, C194349, TO-263-5, khoảng 0,54 USD, kho 39 596) hoặc LM2596S-5.0/NOPB (TI, C116713) | |

⚠️ **Nhiệt:** hiệu suất khoảng 80 % ở 12 V / 3 A, tức tổn hao khoảng 3,75 W, trong đó IC chịu khoảng 2 W (phần còn lại ở diode và cuộn cảm). TO-263 có RθJA ≈ 30–50 °C/W tùy diện tích đồng, nên IC nóng thêm khoảng 60–100 °C, không chạy liên tục 3 A được nếu không có mảng đồng lớn và via tản nhiệt.
- Tải thực của board cảm biến (ESP32-S3 khoảng 0,35 A đỉnh khi phát Wi-Fi, cộng cảm biến bụi và CO₂ khoảng 0,1–0,15 A mỗi con) ước khoảng **≤ 1 A** ❓.
- Đề xuất thiết kế cho **2 A liên tục**, kèm khoảng 6 cm² đồng ở lớp TOP và lớp trong, nối bằng via.

⚠️ Khi pin gần cạn (7,5 V) mà tải 3 A, LM2596 sát vùng sụt áp (độ sụt khoảng 1,2–1,5 V) ❓. Với tải ≤ 2 A thì đủ dư.

ℹ️ Chính datasheet TI gợi ý **LMR51430** (đồng bộ, 500 kHz / 1,1 MHz, 4,5–36 V, 3 A). Hiệu suất cao hơn và linh kiện nhỏ hơn nhiều. Nên cân nhắc nếu board phải gọn.

---

## 4. Phương án sửa: thêm IC sạc CC/CV cho 3S

### Phương án A (khuyên dùng): áp vào 15–20 V + IC sạc hạ áp CN3763

```
Adapter 19 V (hoặc USB-C PD 20 V qua CH224Q)
   └─► Bảo vệ vào: cầu chì PTC + chống ngược cực + TVS
        └─► CN3763: sạc CC/CV 12,6 V, dòng sạc đặt bằng điện trở (ví dụ 1,5–2 A)
             └─► P+ / P− ──► pin 3S + BM3451 (bảo vệ, cân bằng)
                    └─► LM2596S-5.0 ──► 5 V / 2 A cho board cảm biến
```

- **CN3763** (C84108, SSOP-10, khoảng 0,47 USD, kho 3 711):
  - Vin 6,6–30 V, sạc 3S cố định 12,6 V, tối đa 4 A.
  - Có sạc nhỏ giọt, ngắt khi đầy, tự nạp lại và khóa áp thấp (UVLO).
  - Là bộ sạc hạ áp (buck), nên Vin phải cao hơn áp pin cộng độ sụt ❓ (khoảng ≥ 15 V, cần đối chiếu datasheet CN3763).
- **Có thể tận dụng board CH224Q hiện tại:** đặt cứng CFG để xin **20 V**, ví dụ bằng điện trở trên CFG1 theo datasheet CH224Q ❓. Khi đó đầu vào vẫn là USB-C, không cần adapter riêng. Sạc 2 A ở 12,6 V chỉ khoảng 30 W, adapter PD 45 W là đủ.
- Phương án khác cho bộ sạc: **BQ24610RGER** (C19384, VQFN-24, 5–28 V, 1–6 cell, tối đa 10 A, có NTC). Mạnh hơn nhưng phức tạp hơn (cần MOSFET ngoài).

### Phương án B: giữ cố định 12 V

Cần IC sạc **tăng áp hoặc tăng-giảm áp** (boost / buck-boost) vì 12 V < 12,6 V, ví dụ dòng BQ2571x ❓. Linh kiện nhiều, layout khó, không phù hợp quy mô đồ án. **Không khuyên dùng.**

### Phương án C: 12 V cố định, không có IC sạc

❌ Không chấp nhận, lý do ở mục 3.1.

### Các điểm chung cần thêm

1. **Đường cấp nguồn khi đang sạc (power path):** BM3451 nối kiểu chung cổng (sạc và tải cùng ở P+/P−). Khi đang sạc mà board vẫn chạy, dòng tải đi qua bộ sạc. CN3763 có thể không nhận ra điều kiện ngắt khi đầy (ngắt ở C/10) và giữ pin ở 12,6 V lâu ❓. Có hai cách:
   - Thêm diode lý tưởng (ideal diode) hoặc Schottky để LM2596 lấy nguồn trực tiếp từ adapter khi có adapter.
   - Hoặc chấp nhận giữ pin ở mức đầy, đổi lại tuổi thọ cell giảm.
2. **Bảo vệ đầu vào:**
   - Polyfuse 3 A.
   - Chống ngược cực bằng P-MOSFET (hoặc Schottky, chịu sụt áp khoảng 0,4 V).
   - TVS SMBJ24A với đầu vào 19–20 V. Riêng chân VIN của CN3763 tối đa 30 V ❓.
3. **Cầu chì phía pin:** cầu chì 5–7,5 A gắn sát B+, để có lớp bảo vệ thứ hai ngoài BM3451.
4. **Connector pin:** JST XH 4 chân cho dây cân bằng (B−, 1S, 2S, B+) và connector riêng cho dây dòng lớn (XT30 hoặc cầu đấu 5,08 mm). Ghi rõ thứ tự cắm theo hướng dẫn của BM3451: **GND phải nối trước** (datasheet mục 8, "Breaking wire").
5. **Báo trạng thái (tùy chọn):** LED sạc / đầy từ chân CHRG/DONE của CN3763; chia áp pin vào ADC của ESP32-S3 để đo dung lượng còn lại (dùng chia áp trở cao, ví dụ 1 MΩ / 220 kΩ, có tụ lọc).

---

## 5. Ảnh hưởng tới PCB

- **Thay hoặc gỡ** khối USB-C PD hiện có (CH224Q, mux LED, DIP switch), trừ khi chọn phương án A dùng chính CH224Q ở 20 V.
- **Kích thước:** ước khoảng 60 × 50 mm ❓. Board hiện tại 45,72 × 33,02 mm không đủ cho:

  | Linh kiện | Kích thước chiếm chỗ |
  |---|---|
  | TO-263 | khoảng 10 × 15 mm |
  | Cuộn 33 µH | khoảng 12 × 12 mm |
  | Cuộn của bộ sạc | khoảng 10 × 10 mm |
  | 2–3 tụ điện phân | Ø8 × 10 mm |
  | BM3451 TSSOP-28 | |
  | 2 MOSFET, 3 nhánh cân bằng | |
  | Connector | 3–4 cái |

- **Giữ 4 lớp:** In1/In2 làm mặt phẳng **P−** (GND hệ thống). B− là một vùng đồng riêng, nhỏ, trên lớp ngoài.
- **Net class / rule cần sửa** so với bộ rule hiện tại (`design/rang-buoc-pcb-nguon-usb-c.md`):

  | Net / vùng | Đề xuất |
  |---|---|
  | VIN 19–20 V | 0,8 mm, clearance 0,2 mm |
  | B+, B−, P+, P− (đường dòng pin) | vùng đồng hoặc dây ≥ 2 mm (4 A, 1 oz, ΔT ≈ 10 °C) |
  | SW của LM2596 (nút chuyển mạch) | ngắn, rộng; vòng Cin → VIN → diode → GND nhỏ nhất có thể |
  | Đường đo cell VC3–VC5, Rsense | 0,25 mm, đi Kelvin, tránh xa nút SW |
  | Tín hiệu | giữ 0,254 mm / 0,1524 mm |

- **Layout theo datasheet LM2596** (mục 9.4): dây dòng lớn ngắn và rộng, Cin và diode sát IC, cuộn cảm hở lõi đặt xa đường hồi tiếp.

---

## 6. Các bước thực hiện

1. **Chốt đầu vào:** chọn phương án A (adapter 19 V hay USB-C PD 20 V). Nếu buộc phải 12 V thì cần đánh giá phương án B.
2. **Chốt IC bảo vệ:** BM3451VJDC-T28A (tự mua, hàn tay), hoặc đổi sang SLM8254AAV / BQ7790509PWR có trong kho.
3. **Đọc datasheet CN3763**, tính:
   - Điện trở đặt dòng sạc.
   - Cuộn cảm, tụ.
   - Áp vào tối thiểu.
   - Điện trở cho NTC (nếu dùng).
4. **Vẽ schematic** theo ba khối: bảo vệ đầu vào + sạc, BMS, buck 5 V. Mỗi linh kiện có MPN.
5. **ERC**, rồi so netlist với sơ đồ mẫu trong datasheet (Hình 6(c) của BM3451, Hình 9-13 của LM2596).
6. **Floorplan PCB**, đặt net class/rule như mục 5, đi dây, DRC.
7. **Thử nghiệm theo thứ tự an toàn:**
   1. Nguồn lab có giới hạn dòng, **chưa gắn cell**: kiểm tra 5 V ra; kiểm tra áp và dòng ra của CN3763 bằng tải điện tử.
   2. Thay cell bằng **bộ giả lập cell** (3 nguồn nối tiếp hoặc chuỗi điện trở chia áp): đo ngưỡng quá nạp / quá xả / cân bằng của BM3451, đối chiếu Bảng 1 và 4.
   3. Ngắn mạch đầu ra qua công tắc: phải ngắt trong khoảng 100–600 µs.
   4. Cuối cùng mới gắn cell thật, có cầu chì, sạc lần đầu khi có người theo dõi.

---

## 7. Câu hỏi cần bạn trả lời

1. Có bắt buộc đầu vào **đúng 12 V** không? Nếu được, chọn adapter 19 V hay USB-C PD 20 V (dùng lại CH224Q)?
2. Tải 5 V thực tế tối đa bao nhiêu ampe? Ước tính hiện tại ≤ 1 A cho ESP32-S3 + cảm biến.
3. Dung lượng pin và loại cell (18650? bao nhiêu mAh)? Con số này quyết định dòng sạc (thường 0,5 C).
4. Có cần cân bằng cell không? Nếu cần thì BM3451 TSSOP-28 (tự mua) là lựa chọn hợp lý. Nếu không cần thì dùng SLM8254AAV có sẵn trong kho.
5. Giới hạn kích thước board / vỏ hộp?
