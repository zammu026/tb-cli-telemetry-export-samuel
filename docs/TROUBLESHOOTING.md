# TROUBLESHOOTING

- **401 Unauthorized**: revisar usuario/contraseña.
- **TLS/Certificados**: poner `verify_tls: false` solo para pruebas.
- **Device not found**: verificar nombre exacto en ThingsBoard.
- **Límites de API / timeouts**: reducir `max_points_per_request` o forzar `segment_strategy: fixed` con `segment_fixed: 12h` o `1d`.
