{#-
  Custom generic test: gagal kalau ada nilai < 0 di kolom.
  NULL diabaikan (urusan test not_null).
  Pakai di yml:  data_tests: [non_negative]
-#}
{% test non_negative(model, column_name) %}
select {{ column_name }}
from {{ model }}
where {{ column_name }} < 0
{% endtest %}
