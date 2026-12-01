# TÀI LIỆU TOÀN DIỆN VỀ BỐI CẢNH, ÂM THANH VÀ HÌNH ẢNH TRÒ CHƠI CASINO BLACKJACK

> **Thư mục dự án:** d:/game/TCGG/TCG.Card.Shop.Simulator_LinkNeverDie.Com/BepInEx/blackjack  
> **Phiên bản:** 1.0 (Card Shop Simulator - Casino Edition)  
> **Ngôn ngữ phát triển:** HTML5, CSS3, JavaScript (Web Engine) & Asset Modding (Game Engine)

---

## I. BỐI CẢNH TRÒ CHƠI (GAME LORE & CONTEXT)

Trò chơi **Casino Blackjack (Xì Dách Quốc Tế)** được xây dựng dựa trên phân hệ mini-game cá cược cao cấp từ bản mod _CardBet (CasinoPlus)_ trong tựa game **TCG Card Shop Simulator**.

### 1. Ý tưởng & Không gian bối cảnh

- **Không gian:** Khu vực sảnh VIP / Bàn cá cược ngầm nằm phía sau cửa hàng thẻ bài thịnh vượng của bạn. Khi màn đêm buông xuống và cửa hàng đóng cửa, nơi đây biến thành một câu lạc bộ bài kín dành cho các nhà sưu tập thẻ bài triệu phú và những tay cược chuyên nghiệp.
- **Phong cách thẩm mỹ:** Sòng bạc cổ điển Monte Carlo kết hợp Las Vegas hiện đại:
  - Bàn tròn hình móng ngựa phủ lớp nỉ nhung xanh lục bảo sang trọng (_Casino Green Felt_).
  - Viền bàn bọc gỗ sồi đánh bóng phối viền mạ vàng bóng bẩy.
  - Ánh đèn vàng rọi tập trung xuống trung tâm bàn, tôn lên vẻ hào nhoáng của từng xấp chip cược và những quân bài sắc nét.
- **Vai trò:**
  - **Người chơi (Player):** Nhà sưu tập bước vào bàn cược với số vốn trong tay, đặt các mệnh giá chip từ đến và đưa ra các quyết định chiến thuật: _Rút bài (Hit)_, _Dừng bài (Stand)_, hoặc _Gấp đôi tiền cược (Double Down)_.
  - **Nhà cái (Dealer):** Vị đại diện sòng bài điềm tĩnh, tuân thủ nghiêm ngặt luật casino quốc tế: _Bắt buộc rút thêm khi dưới 17 điểm và dừng lại ở từ 17 điểm trở lên_. Mục tiêu là đạt 21 điểm hoặc điểm số cao hơn Dealer mà không bị quắc (Bust).

---

## II. CHI TIẾT HỆ THỐNG ÂM THANH (AUDIO SFX)

Tất cả các file âm thanh đều được định dạng .ogg chất lượng cao, ghi lại chân thực từng tiếng động vật lý tại bàn casino:

|  STT   | Tên file âm thanh   | Bối cảnh & Tình huống kích hoạt trong trò chơi                                                                                         | Mô tả âm thanh                                                                                |
| :----: | :------------------ | :------------------------------------------------------------------------------------------------------------------------------------- | :-------------------------------------------------------------------------------------------- |
| **1**  | chip_lay.ogg        | **Người chơi đặt cược (Betting):** Phát ra mỗi khi người chơi nhấp chọn chip (, , , ) hoặc click vào ô cược trên bàn.                  | Tiếng lách cách đanh gọn, chắc nịch của chip nhựa ceramic va chạm xuống mặt bàn gỗ lót nỉ.    |
| **2**  | bj_card-slide-1.ogg | **Rút bài từ hộc chia (Dealing - Card 1):** Khi Dealer bắt đầu rút lá bài đầu tiên chia cho Người chơi.                                | Tiếng lá bài trượt nhẹ nhàng, êm ru trên bề mặt nỉ nhung của bàn.                             |
| **3**  | bj_card-slide-2.ogg | **Rút bài thứ hai (Dealing - Card 2):** Khi Dealer chia lá bài thứ hai cho Người chơi.                                                 | Biến thể âm thanh trượt bài, tạo cảm giác chia bài liên tục và tự nhiên.                      |
| **4**  | bj_card-slide-5.ogg | **Người chơi chọn Rút (Hit Action):** Khi người chơi nhấn nút _Hit_ để nhận thêm bài.                                                  | Tiếng miết bài dứt khoát của Dealer đưa lá bài đến vị trí của bạn.                            |
| **5**  | bj_card-slide-6.ogg | **Nhà cái rút bài (Dealer Draw):** Khi Dealer lật bài úp và rút thêm bài cho mình.                                                     | Âm thanh trượt bài nhịp điệu nhanh và chuẩn xác của chuyên viên chia bài.                     |
| **6**  | bj_card-place-1.ogg | **Đặt lá bài xuống bàn (Card Stop 1):** Thời điểm lá bài chạm hẳn vào ô bài của người chơi.                                            | Tiếng phẩy nhẹ và chạm êm ái của chất liệu giấy ép cao cấp xuống mặt nỉ.                      |
| **7**  | bj_card-place-2.ogg | **Đặt lá bài úp của Dealer (Hole Card):** Khi chia lá bài bí mật úp mặt của nhà cái.                                                   | Âm thanh đặt bài đầm và dứt khoát.                                                            |
| **8**  | bj_card-place-3.ogg | **Lật mở lá bài úp (Dealer Reveal):** Thời điểm Dealer lật bài để tính điểm phân định thắng bại.                                       | Tiếng gõ nhẹ tạo cảm giác hồi hộp, kịch tính khi lộ điểm bài.                                 |
| **9**  | bj_card-fan-1.ogg   | **Xòe bài / Bắt đầu ván mới:** Khi Dealer xòe bài hoặc xáo lại bộ bài trong hộc chia (Shoe).                                           | Tiếng loạt xoạt rộn ràng khi các mép lá bài miết qua nhau.                                    |
| **10** | bj_card-shove-2.ogg | **Gom bài kết thúc ván (Collect Cards):** Khi ván đấu kết thúc, Dealer thu gom tất cả các lá bài về khay chứa bài bỏ (_Discard Tray_). | Tiếng miết dồn cọc bài tạo cảm giác ván cược đã hoàn tất, chuẩn bị vòng mới.                  |
| **11** | slot_coins.ogg      | **Chiến thắng / Trả thưởng (Payout & Win):** Phát ra khi Người chơi thắng cược hoặc đạt **Blackjack tự nhiên (3:2)**.                  | Tiếng hàng chục đồng xu và phỉnh kim loại rào rào trút xuống khay nhận tiền mừng chiến thắng. |

---

## III. CHI TIẾT HỆ THỐNG HÌNH ẢNH GIAO DIỆN & BÀN CHƠI (UI & ENVIRONMENT ASSETS)

|  STT  | Tên file hình ảnh   | Bối cảnh & Vai trò sử dụng                                                                                 | Chi tiết hiển thị                                                                                                                           |
| :---: | :------------------ | :--------------------------------------------------------------------------------------------------------- | :------------------------------------------------------------------------------------------------------------------------------------------ |
| **1** | bj_felt_print.png   | **Mặt nỉ bàn cược Blackjack:** Là lớp họa tiết vòng cung in chữ kim nhũ trên mặt bàn nỉ xanh.              | Hiển thị các quy tắc casino chuẩn: _BLACKJACK PAYS 3 TO 2_, _Dealer must draw to 16 and stand on all 17s_, các cung chia vị trí người chơi. |
| **2** | lobby_blackjack.png | **Biểu tượng sảnh / Menu:** Nút chọn bàn chơi Blackjack tại quầy lễ tân sòng bạc hoặc menu chọn phòng.     | Logo mini cách điệu quân Át và Bồi kèm dòng chữ Blackjack sang trọng.                                                                       |
| **3** | coin_you.png        | **Chip tiền của Người chơi:** Đại diện cho số dư ngân sách và đống chip của Player đặt lên bàn.            | Đồng tiền vàng viền nổi khắc biểu tượng người chơi.                                                                                         |
| **4** | coin_them.png       | **Chip tiền của Nhà cái (Casino House):** Đại diện cho kho tiền của sòng bạc.                              | Đồng phỉnh bạc phong cách ngân hàng casino uy quyền.                                                                                        |
| **5** | slot_coin.png       | **Icon tiền tệ trên thanh trạng thái:** Xuất hiện ở góc trên bên trái màn hình cạnh mục Balance.           | Biểu tượng đồng xu vàng nhỏ gọn hiển thị mức tiền khả dụng của bạn.                                                                         |
| **6** | bj_cards.png        | **Sprite Sheet bài tổng thể (1536 x 1876 px):** Dùng để nạp texture tổng thể vào game 3D và engine render. | Bảng ma trận 7 hàng x 8 cột gồm toàn bộ 52 quân bài rõ nét, không lỗi font, kèm mặt sau bài CB.                                             |
| **7** | bj_card.png         | **Bản sao tương thích của Sprite Sheet:** Đảm bảo code gọi tên số ít hay số nhiều đều load chính xác.      | Hoàn toàn giống bj_cards.png.                                                                                                               |

---

## IV. DATASET TOÀN BỘ BỘ BÀI 56 LÁ (cards_dataset/)

Tất cả các lá bài lẻ đều được xuất dưới dạng ảnh PNG trong suốt độ phân giải cao tại thư mục:  
cards_dataset/

### 1. Bốn chất bài tiêu chuẩn (52 quân)

Mỗi chất bài gồm đầy đủ 13 bậc: **A (Át), 2, 3, 4, 5, 6, 7, 8, 9, 10, J (Bồi/Jack), Q (Đầm/Queen), K (Già/King)**:

1. **Bộ Bích (♠ Spades - Màu đen tuyền #141414):**
   - Biểu trưng cho sức mạnh và sự quyết đoán.
   - Các file: A_of_spades.png, 2_of_spades.png, 3_of_spades.png, 4_of_spades.png, 5_of_spades.png, 6_of_spades.png, 7_of_spades.png, 8_of_spades.png, 9_of_spades.png, 10_of_spades.png, J_of_spades.png, Q_of_spades.png, K_of_spades.png.
2. **Bộ Cơ (♥ Hearts - Màu đỏ Ruby #D71E2D):**
   - Biểu trưng cho may mắn, đam mê và cảm xúc thăng hoa.
   - Các file: A_of_hearts.png, 2_of_hearts.png, 3_of_hearts.png, 4_of_hearts.png, 5_of_hearts.png, 6_of_hearts.png, 7_of_hearts.png, 8_of_hearts.png, 9_of_hearts.png, 10_of_hearts.png, J_of_hearts.png, Q_of_hearts.png, K_of_hearts.png.
3. **Bộ Rô (♦ Diamonds - Màu đỏ Ruby #D71E2D):**
   - Biểu trưng cho sự thịnh vượng, tiền tài và kim cương lấp lánh.
   - Các file: A_of_diamonds.png, 2_of_diamonds.png, 3_of_diamonds.png, 4_of_diamonds.png, 5_of_diamonds.png, 6_of_diamonds.png, 7_of_diamonds.png, 8_of_diamonds.png, 9_of_diamonds.png, 10_of_diamonds.png, J_of_diamonds.png, Q_of_diamonds.png, K_of_diamonds.png.
4. **Bộ Chuồn / Tép (♣ Clubs - Màu đen tuyền #141414):**
   - Biểu trưng cho trí tuệ, cơ hội và cây ba lá may mắn.
   - Các file: A_of_clubs.png, 2_of_clubs.png, 3_of_clubs.png, 4_of_clubs.png, 5_of_clubs.png, 6_of_clubs.png, 7_of_clubs.png, 8_of_clubs.png, 9_of_clubs.png, 10_of_clubs.png, J_of_clubs.png, Q_of_clubs.png, K_of_clubs.png.

### 2. Các quân bài đặc biệt & Mặt sau (4 quân)

| Tên file            | Vai trò trong trò chơi                                                                                                                                                                         |
| :------------------ | :--------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **card_back.png**   | **Mặt sau lá bài Hoàng Gia:** Họa tiết quả trám đan lưới màu xanh Navy thẫm viền chỉ vàng kim, ở giữa là huy hiệu hoàng gia. Dùng làm lá bài úp bí mật của Dealer và các cọc bài chờ trên bàn. |
| **card_blank.png**  | **Lá bài trắng trơn:** Dùng làm phôi bài dự phòng hoặc hiệu ứng chuyển cảnh lật bài rỗng.                                                                                                      |
| **joker_red.png**   | **Quân Phăng-teo đỏ (Joker Red):** Quân hề mang ngôi sao may mắn, dùng cho các mini-game biến thể hoặc phân định quyền đi trước.                                                               |
| **joker_black.png** | **Quân Phăng-teo đen (Joker Black):** Quân bài đặc biệt phiên bản màu đen cổ điển.                                                                                                             |

---

## V. CẤU TRÚC BỘ MÃ NGUỒN WEB HOÀN CHỈNH

1. **index.html:**
   - Trang giao diện tương tác trực tiếp chạy ngay trên mọi trình duyệt (Chrome, Cốc Cốc, Edge).
   - Thiết kế chuẩn bàn casino móng ngựa với viền gỗ và mặt thảm nỉ xanh ánh sáng 3D.
   - Tích hợp đầy đủ khay chip (, , , ), các nút hành động (Hit, Stand, Double, Deal, Clear).
   - Hoạt ảnh bài bay mượt mà và âm thanh tương tác theo thời gian thực.
2. **blackjack.js:**
   - Bộ máy logic chuẩn quốc tế:
     - Tính điểm chuẩn với con Át linh hoạt (1 hoặc 11 điểm).
     - Luật trả thưởng Blackjack tự nhiên tỷ lệ 3:2.
     - Trí tuệ nhân tạo Dealer tự động quyết định rút bài khi điểm nhỏ hơn hoặc bằng 16 và dừng khi từ 17 trở lên.
     - Khả năng xáo bài ngẫu nhiên (Fisher-Yates Shuffle).

---

_Tài liệu được tạo tự động bởi Antigravity Assistant._
