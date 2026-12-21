# AgroCoop 4.0 — Assistente Inteligente

Sistema web (Streamlit + Google Gemini) com login, cadastro, início, assistente,
procedimentos, lista de compras e caderno de campo (contas de produtor).

## Executar localmente
```bash
pip install -r requirements.txt
streamlit run app.py
```
Arquivo `.env`:
```
GEMINI_API_KEY="sua_chave"
```

## Publicar no Streamlit Community Cloud
Envie o projeto ao GitHub (sem `.env`), crie o app apontando para `app.py`
e cadastre a variável GEMINI_API_KEY em **Advanced settings → Secrets**.

**Atenção:** o disco do Streamlit Cloud é temporário. Contas e registros em `agrocoop.db`
podem se perder quando o app reinicia; para uso real, use um banco externo (ex.: PostgreSQL).

O histórico de `logs_atendimento.csv`, se estiver na pasta, é importado na primeira execução.
