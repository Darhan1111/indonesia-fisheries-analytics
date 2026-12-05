{#-
  Harga per kg = nilai (rupiah) / (volume (ton) x 1000).
  safe_divide -> NULL (bukan error) kalau volume 0 atau NULL.
  Asumsi: nilai sudah dalam RUPIAH dan volume dalam TON (dinormalisasi di staging).
  Pakai: {{ safe_price_per_kg('value_idr', 'volume_ton') }}
-#}
{% macro safe_price_per_kg(value_idr_col, volume_ton_col) %}
    safe_divide({{ value_idr_col }}, {{ volume_ton_col }} * 1000)
{% endmacro %}
