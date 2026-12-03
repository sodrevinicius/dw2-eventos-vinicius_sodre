# DER Simplificado — Sistema de Gestão de Eventos Acadêmicos

```mermaid
erDiagram
    USUARIOS ||--o{ EVENTOS : organiza
    USUARIOS {
        int id PK
        string nome
        string email
        string senha_hash
        string perfil
    }
    EVENTOS {
        int id PK
        string titulo
        text descricao
        string data_evento
        string horario
        string local
        int vagas
        int organizador_id FK
    }