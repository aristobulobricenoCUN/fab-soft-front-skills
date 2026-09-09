# Esquema de test_plan_<modulo>.json

```json
{
  "modulo": "Registro de usuario",
  "cp_asignados_max": 10,
  "casos": [
    {
      "id": "CP-001",
      "categoria": "camino_feliz",
      "titulo": "Registro exitoso con datos válidos",
      "pasos": ["Navegar a /registro", "Llenar todos los campos con datos válidos", "Click en Registrar"],
      "resultado_esperado": "Se muestra confirmación y el usuario aparece en el listado"
    },
    {
      "id": "CP-002",
      "categoria": "campo_obligatorio_vacio",
      "titulo": "Email vacío bloquea el registro",
      "pasos": ["Navegar a /registro", "Dejar el campo email vacío", "Click en Registrar"],
      "resultado_esperado": "Se muestra mensaje de campo obligatorio y no se envía el formulario"
    }
  ]
}
```

## Esquema de results_<modulo>.json

```json
{
  "modulo": "Registro de usuario",
  "resultados": [
    {
      "id": "CP-001",
      "estado": "pass",
      "actionLog": [
        {"accion": "navegar", "detalle": "/registro", "timestamp": "2026-09-08T10:00:00Z"},
        {"accion": "click", "detalle": "Registrar", "timestamp": "2026-09-08T10:00:05Z"}
      ]
    },
    {
      "id": "CP-002",
      "estado": "fail",
      "bug_id": "BUG-001",
      "evidencia": "evidence/BUG-001.png",
      "network_log": "network-log-BUG-001.json",
      "actionLog": ["..."]
    }
  ]
}
```
