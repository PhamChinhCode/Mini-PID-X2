# Mini PID X2

Board điều khiển 2 động cơ DC chổi than có encoder, chạy vòng PID trên STM32F103C8T6. Thiết kế bằng **KiCad 10**, kích thước **55 × 40 mm**.

![Mini PID X2 - 3D](images/MiniPID_3d.png)

## Hình ảnh

| Mặt trên | Mặt dưới |
|---|---|
| ![Mặt trên](images/MiniPID_top.png) | ![Mặt dưới](images/MiniPID_bottom.png) |

Mặt dưới có các pad test được in tên: SWD (3V3, DIO, CLK, GND), J8 (5V, CTL1–CTL3, GND) và chân của hai cổng động cơ M1/M2 (OUT1, GND, ENA, ENB, 3V3, OUT2).

## Tính năng

- Điều khiển **2 động cơ DC** bằng 2 × **DRV8871** (H-bridge tích hợp, giới hạn dòng 1,94 A bằng R_ILIM 33 kΩ).
- **2 kênh encoder A/B** với điện trở kéo lên 10 kΩ và bộ lọc RC (1 kΩ + 1 nF).
- MCU **STM32F103C8T6**, thạch anh 16 MHz, USB Full-Speed qua cổng **USB-C**.
- Nguồn vào **VIN** (pin 2S–6S, tối đa 25.2 V; từ 2026-11-24, trước đó 2S–4S):
  - Chống cắm ngược cực bằng P-MOSFET **AO4485** (−40 V, SO-8, cùng mã bo F4), gate được kẹp bằng Zener 10 V.
  - TVS **SMAJ26A** (thay SMAJ18A) và tụ hóa 100 µF/35 V (25.2 V = 72 % định mức).
  - Cầu chia đo điện áp VIN đưa về ADC.
- **Buck 5 V LMR51606** (đồng bộ, tối đa 0,6 A), ghép OR bằng diode với VBUS của USB-C. Thay MP2359 từ 2026-11-24 để dùng chung mã với PID-G4 và hệ RobotControl.
- **LDO 3,3 V AP2112K-3.3** cho MCU và encoder.
- 3 ngõ vào điều khiển ngoài (J8), mỗi ngõ có LED báo trạng thái.
- Cổng UART, I2C và SWD riêng; nút RESET, BOOT0 và USER.

## Cấu trúc thư mục

| Đường dẫn | Nội dung |
|---|---|
| `MiniPID_Manual.kicad_pro` / `.kicad_sch` / `.kicad_pcb` | Project KiCad: schematic và PCB |
| `MiniPID_Manual.kicad_sym` | Thư viện symbol riêng của project (LMR51606, MP2359DJ cũ) |
| `MiniPID_Manual.pretty/` | Thư viện footprint riêng |
| `BOM_MuaHang.csv` | Danh sách mua linh kiện đã gộp mã (33 mã, 87 linh kiện mỗi board), có mã LCSC |
| `bom/ibom.html` | Interactive BOM, mở bằng trình duyệt để hỗ trợ hàn |
| `gerber_to_order/` | Gerber nén zip để đặt mạch (JLCPCB, PCBWay, Elecrow, FusionPCB) |
| `images/` | Ảnh render 3D, mặt trên và mặt dưới của PCB |
| `tools/` | CLI `minipid` bọc `kicad-cli` và `pcbnew` (xem `tools/README.md`) |
| `legacy/` | Dữ liệu gốc từ EasyEDA Pro (file `.epro`, symbol và footprint đã import) |

## Connector

| Ref | Loại | Chân |
|---|---|---|
| J1 | Terminal KF128 5.08 mm, nguồn vào | 1 VIN (+), 2 GND (từ REV 1.1) |
| J2 / J3 | JST PH 6P, động cơ 1 / 2 | 1 OUT1, 2 GND, 3 ENC_A, 4 ENC_B, 5 +3V3, 6 OUT2 |
| J4 | USB-C | USB 2.0 FS, CC 5,1 kΩ (thiết bị) |
| J5 | PicoBlade 4P, UART | 1 +3V3, 2 TX, 3 RX, 4 GND |
| J6 | PicoBlade 4P, I2C | 1 GND, 2 +3V3, 3 SDA, 4 SCL |
| J7 | Header 2.54 mm 4P, SWD | 1 +3V3, 2 SWDIO, 3 SWCLK, 4 GND |
| J8 | JST PH 5P, điều khiển | 1 +5V, 2 CTL1, 3 CTL2, 4 CTL3, 5 GND |

> Encoder được cấp **3,3 V** từ J2/J3. Encoder Hall loại 5 V cần kiểm tra lại mức điện áp trước khi dùng.

## Mở và xuất file

```bash
kicad MiniPID_Manual.kicad_pro
```

```bash
kicad-cli sch erc MiniPID_Manual.kicad_sch
```

```bash
kicad-cli pcb drc --schematic-parity MiniPID_Manual.kicad_pcb
```

## Ghi chú thiết kế

- Buck LMR51606 (V_FB 0,8 V) với R4 = 51 kΩ, R5 = 10 kΩ cho Vout ≈ 4,88 V. Sau diode OR, rail +5V còn khoảng 4,5 V.
- LMR51606 là buck đồng bộ nên không cần diode bắt. Cuộn cảm 22 µH SWPA5040S220MT, tụ ra 10 µF 50 V × 2.
- Dòng 5 V tối đa giảm từ ~1 A (MP2359) xuống **0,6 A**. Tải thực tế (LDO 3V3 + J8) dưới 0,3 A.
- Tụ vào C3, C4 đặt sát U1, mass có via ngay cạnh. Cầu chia FB (R4, R5) nằm cạnh chân FB, không đi dây dưới L1.
- L1 phải có dòng bão hòa lớn hơn ngưỡng cắt dòng của LMR51606 (tối đa 1,4 A). Không thay lại bằng SRN4018-220M (0,95 A).
- Giới hạn dòng động cơ 64/33 = 1,94 A, dưới mức 2 A của đầu JST PH. Đây là dòng ngắn hạn: DRV8871 tỏa khoảng 2 W mỗi con ở mức này, cần đo nhiệt khi chạy thật.
- DRV8871 tự ngắt khi VIN dưới khoảng 6,4 V, nên pin 2S gần cạn sẽ làm động cơ dừng.
- R33 kéo CTL3 lên +5V, nên J8 để hở thì CTL3 = 1. CTL1, CTL2 vào chân chịu 5 V, firmware bật pull-up nội.
- R11, R12 để DNP khi dùng trong hệ PalletGo (bo F4 đã có 4,7k). Dùng MiniPID độc lập qua I2C thì lắp 5,1k.

## Thay đổi ở REV 1.1 (2026-12-29)

> **J1 đổi thứ tự chân so với REV 1.0:** giờ chân 1 là VIN (+), chân 2 là GND, giống bo nguồn và bo F4. Bo REV 1.0 thì ngược lại. Xem chữ REV ở mặt dưới trước khi đấu dây.

| Chỗ sửa | Trước | Sau |
|---|---|---|
| Đường mass từ C3 về U1 | khoảng 32 mm | khoảng 7 mm |
| C4 (100 nF) đến chân VIN của U1 | 7,8 mm | 1,7 mm |
| L1 | SRN4018-220M | SWPA5040S220MT (C68434) |
| Q1 | HD304P140S, DFN 3×3 | AO4485, SO-8 (C51499) |
| R15, R16 | 22k (2,9 A) | 33k (1,94 A) |
| C17, C18 | 20 pF | 10 pF (thạch anh CL 9 pF) |
| LED1, LED2 | xanh dương | đỏ KT-0603R |
| C2 (lọc VIN_SENSE) | cạnh cầu chia | cạnh chân PA4 |
| Pad tản nhiệt U4, U5 | nối bằng nan | nối đồng liền |
| D5 | DNP | bỏ khỏi mạch |
| H1–H4 | hở | nối GND |
| Nhãn J8 mặt dưới | CTL1 và CTL3 in ngược | đúng |

ERC 0 lỗi. DRC không có chập mạch, vi phạm khe hở hay net hở; còn 14 lỗi courtyard do linh kiện đặt sát nhau (REV 1.0 cũng có 14) và vài cảnh báo chữ in. Bản trước khi sửa nằm trong `backup_truoc_sua_loi/`.

## Mô phỏng dòng trên đồng (REV 1.1)

Thư mục `mo_phong_dong/`: chia đồng hai mặt thành lưới điện trở ô 0,05 mm rồi tính dòng một chiều. Điều kiện: hai động cơ cùng 1,94 A, 5 V tải 0,6 A, VIN 7 V, tổng vào 4,38 A, đồng 1 oz ở 70 °C, thành via 18 µm.

![Mật độ dòng](mo_phong_dong/ban_do_dong.png)

| Đường | Sụt áp | Chỗ đậm nhất |
|---|---|---|
| J1 → Q1 | 8 mV | 1,9 A/mm |
| Q1 → U4 / U5 | 39 / 23 mV | 2,7 A/mm ở đoạn 0,8 mm vào chân IC |
| GND về J1 | 8 mV | 2,5 A/mm giữa chân J3 |
| OUT1 / OUT2 mỗi động cơ | 5 / 12 mV | 2,9 / 3,2 A/mm |
| +5V → J8 | 21 mV | 0,8 A/mm |

Theo IPC-2221, đoạn 0,8 mm mang 1,94 A nóng thêm khoảng 9 °C. Không có chỗ nào bắt buộc sửa. VIN đổi mặt cạnh C1 qua 8 via, mỗi via dưới 0,5 A. Nếu sửa PCB lần tới: nới OUT2 (đang 0,8 mm) lên khoảng 1,5 mm. Chưa mô phỏng nhiệt của IC, xung PWM và nhiễu.

Chạy lại sau khi sửa PCB: `lay_dong.py` (bằng Python của KiCad), `python chay.py kq.pkl`, `python ve.py kq.pkl ban_do_dong.png`.

## Việc còn tồn

- [ ] Chưa đặt mạch REV 1.1, chưa đo gợn 5 V, nhiệt DRV8871 và dòng kẹt động cơ trên bo thật.
