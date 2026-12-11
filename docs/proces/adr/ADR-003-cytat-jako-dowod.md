# ADR-003: Werdykt bez dosłownego cytatu z treści nie jest dowodem

- Status: przyjęta (21.11, 11:58)
- Kontekst: model językowy może zmyślić fragment; nadzorca musi móc pokazać, gdzie w materiale jest naruszenie.
- Decyzja: każdy cytat przy werdykcie jest sprawdzany w kodzie (`evidence.quote_in_text`); cytat, którego nie ma w treści, jest usuwany przed zapisem. Test `test_every_quote_is_verbatim_in_text` pilnuje tego dla wszystkich próbek.
- Konsekwencje: dashboard podświetla cytat w pełnym tekście; brak „halucynowanych” dowodów niezależnie od źródła werdyktu (reguła czy model).
