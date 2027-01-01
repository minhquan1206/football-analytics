# Phân tích bóng đá 5 giải hàng đầu châu Âu (2014–2020)
Pipeline Python (pandas, SQLite): làm sạch, kiểm tra khóa, tổng hợp và tính chỉ số theo mùa.

## Phát hiện chính
- 12.680 trận, 34.741 bàn so với 33.993 bàn kỳ vọng (xG).
- Đội ghi vượt xG nhiều nhất trong một mùa: Monaco 2016 (+31,0), Juventus 2017 (+26,8), Chelsea 2016 (+23,2).
- Thấp hơn xG nhiều nhất: Sassuolo 2017 (-18,1).
- xG + xA mỗi 90 phút cao nhất (từ 1.800 phút): Ronaldo 2014 (1,53), Messi 2014 (1,43), Messi 2015 (1,42).

## Cách chạy
1. Đặt 7 file CSV vào `data_raw/`.
2. `python -m pip install pandas`
3. Chạy lần lượt `fix_csv_encoding.py`, rồi `01_explore.py` đến `06_export.py`.

## Nguồn dữ liệu
[Football Database](https://www.kaggle.com/datasets/technika148/football-database) của technika148 trên Kaggle.
