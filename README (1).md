# Telco Customer Segmentation Dashboard

Dashboard interaktif untuk mengeksplorasi hasil customer segmentation pada dataset Telco Customer Churn.

## Metode analisis

Notebook analisis menggunakan:
- Preprocessing numerik: imputasi median dan StandardScaler
- Preprocessing kategorik: imputasi modus dan One-Hot Encoding
- Algoritma clustering: K-Means
- Evaluasi jumlah cluster: Elbow Method dan Silhouette Score
- Profiling: tenure, MonthlyCharges, TotalCharges, karakteristik kategorik, dan churn rate

Pada notebook yang menjadi dasar project ini, model akhir menggunakan K-Means dengan K=3.

## Struktur repository

```text
customer-segmentation/
├── app.py
├── requirements.txt
├── README.md
├── customer_segmentation_result.csv
└── cluster_summary.csv
```

## Menjalankan secara lokal

1. Install dependency:

   ```bash
   pip install -r requirements.txt
   ```

2. Pastikan kedua file CSV berada di folder yang sama dengan `app.py`.

3. Jalankan aplikasi:

   ```bash
   streamlit run app.py
   ```

## Deployment ke Streamlit Community Cloud

1. Upload seluruh file yang tercantum pada struktur repository ke GitHub.
2. Buka https://share.streamlit.io/
3. Hubungkan akun GitHub dan pilih repository ini.
4. Pilih branch `main`.
5. Isi Main file path dengan `app.py`, lalu deploy.

## Catatan data

Aplikasi ini membaca hasil analisis yang sudah diekspor dari notebook, bukan menjalankan ulang proses clustering. Karena itu, `customer_segmentation_result.csv` dan `cluster_summary.csv` wajib tersedia di repository bersama `app.py`.
