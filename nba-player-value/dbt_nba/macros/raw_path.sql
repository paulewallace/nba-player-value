{% macro raw_path(filename) -%}
  '{{ var("project_root", "../") }}data/raw/{{ filename }}'
{%- endmacro %}
