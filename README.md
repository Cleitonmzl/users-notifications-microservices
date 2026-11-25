# Users & Notifications Microservices

Projeto final da disciplina de **Arquitetura de Software**: aplicação completa baseada em **Arquitetura de Microsserviços** em Python com **FastAPI**, **SQLAlchemy**, **Pydantic** e **httpx**, composta por dois serviços independentes com bancos de dados isolados, arquitetura em camadas, princípios **SOLID** (`DIP`, `SRP` e `OCP`), padrão de projeto **Strategy** e comunicação HTTP/REST real com **tolerância a falhas**.

---

## Integrantes do Grupo

- **Cleiton Mizael**
- **Pedro Davi**
- **Natanael Lucas**
- **Thiago de Lima**

---

## Visão Geral da Arquitetura

```mermaid
flowchart LR
    Client["Cliente / Swagger / curl"] -->|"HTTP :8001"| US_API["users-service (FastAPI)"]
    Client -->|"HTTP :8002 (independente)"| NS_API["notifications-service (FastAPI)"]

    subgraph US ["users-service (Porta 8001)"]
        UC["UserController"] --> USvc["UserService"]
        USvc --> URepo["UserRepository"]
        URepo --> UDB[("users.db (SQLite)")]
        USvc -->|"SOLID DIP"| NInt["NotificationClientInterface (ABC)"]
        NHttp["NotificationHttpClient (httpx)"] -.->|"implementa"| NInt
    end

    subgraph NS ["notifications-service (Porta 8002)"]
        NC["NotificationController"] --> NSvc["NotificationService"]
        NSvc --> Sctx["NotificationStrategyContext"]
        Sctx --> SE["EmailNotificationStrategy"]
        Sctx --> SS["SmsNotificationStrategy"]
        Sctx --> SP["PushNotificationStrategy"]
        NSvc --> NRepo["NotificationRepository"]
        NRepo --> NDB[("notifications.db (SQLite)")]
    end

    US_API --> UC
    NS_API --> NC
    NHttp -->|"POST /notifications (HTTP/REST síncrono)"| NC
```

### Fluxo de Comunicação e Tolerância a Falhas

1. **Quando ocorre:** Ao cadastrar um novo usuário em `POST /users` no `users-service` (ou sob demanda em `POST /users/{user_id}/retry-notification`).
2. **Quem inicia:** `users-service` (porta `8001`), via `UserService` → `NotificationClientInterface` → `NotificationHttpClient` (`httpx`).
3. **O que é transmitido:** Payload JSON com `user_id`, `recipient` (e-mail ou telefone), `channel` (`EMAIL`, `SMS` ou `PUSH`), `subject` e `message`.
4. **Como o outro serviço responde:** O `notifications-service` (porta `8002`) seleciona dinamicamente a Strategy correspondente ao canal, registra o envio em `notifications.db` e devolve `HTTP 201 Created`.
5. **Se o `notifications-service` estiver fora do ar:** O `NotificationHttpClient` captura `httpx.TimeoutException`, `httpx.RequestError` ou `httpx.HTTPStatusError` sem derrubar a aplicação. O `users-service` conclui o cadastro normalmente com **`HTTP 201 Created`**, mantém `notification_status = "PENDENTE_ENVIO"` em `users.db` e inclui um campo `warning` no JSON de resposta.

---

## Mapeamento dos Requisitos do Projeto Final (PDF)

| Requisito do PDF | Serviço | Localização no Código | Detalhe Técnico |
| :--- | :--- | :--- | :--- |
| **Bancos Isolados** (Item 1) | Ambos | `users-service/app/database/connection.py`<br>`notifications-service/app/database/connection.py` | Cada serviço gerencia exclusivamente seu próprio arquivo SQLite (`users.db` e `notifications.db`), sem chaves estrangeiras entre bancos. |
| **Camada Controller** (Item 2.1) | Ambos | `users-service/app/controllers/user_controller.py`<br>`notifications-service/app/controllers/notification_controller.py` | Rotas REST FastAPI, status codes e injeção de dependências (`Depends`), sem regras de negócio. |
| **Camada Service** (Item 2.2) | Ambos | `users-service/app/services/user_service.py`<br>`notifications-service/app/services/notification_service.py` | Validações (e-mail duplicado, telefone para SMS, destinatário por canal) e orquestração. |
| **Camada Repository** (Item 2.3) | Ambos | `users-service/app/repositories/user_repository.py`<br>`notifications-service/app/repositories/notification_repository.py` | Operações CRUD SQLAlchemy isoladas da regra de negócio e do HTTP. |
| **Camada Model + Schemas (DTO)** (Item 2.4) | Ambos | `*/app/models/*.py`<br>`*/app/schemas/*.py` | Entidades ORM desacopladas dos DTOs Pydantic de entrada/saída. |
| **SOLID — DIP** (Item 3) | `users-service` | `users-service/app/clients/notification_client_interface.py`<br>`users-service/app/clients/notification_http_client.py`<br>`users-service/app/services/user_service.py` | `UserService` depende apenas da abstração `NotificationClientInterface (ABC)`, recebendo `NotificationHttpClient` por injeção de dependência. |
| **SOLID — SRP e OCP** (Item 3) | Ambos | Todas as camadas + `notifications-service/app/strategies/context.py` | Cada classe possui uma única responsabilidade; novos canais são adicionados via `register_strategy` sem alterar código existente. |
| **Padrão Strategy** (Item 4) | `notifications-service` | `notifications-service/app/strategies/base.py`<br>`email_strategy.py`, `sms_strategy.py`, `push_strategy.py`<br>`context.py` | Interface `NotificationStrategy` com implementações concretas selecionadas dinamicamente via dicionário (sem blocos `if/else` acoplados). |
| **Comunicação Real + Resiliência** (Itens 5 e 7) | `users-service` → `notifications-service` | `users-service/app/clients/notification_http_client.py`<br>`users-service/app/services/user_service.py` | Chamada HTTP síncrona real com `httpx` + fallback para `PENDENTE_ENVIO` e recuperação via `POST /users/{id}/retry-notification`. |

---

## Estrutura de Pastas

```text
users-notifications-microservices/
├── .gitignore
├── README.md
├── notifications-service/              # Porta 8002 — banco notifications.db
│   ├── requirements.txt
│   └── app/
│       ├── main.py
│       ├── config.py
│       ├── database/connection.py
│       ├── models/notification.py
│       ├── schemas/notification.py
│       ├── strategies/
│       │   ├── base.py
│       │   ├── email_strategy.py
│       │   ├── sms_strategy.py
│       │   ├── push_strategy.py
│       │   └── context.py
│       ├── repositories/notification_repository.py
│       ├── services/notification_service.py
│       └── controllers/notification_controller.py
└── users-service/                      # Porta 8001 — banco users.db
    ├── requirements.txt
    └── app/
        ├── main.py
        ├── config.py
        ├── database/connection.py
        ├── models/user.py
        ├── schemas/user.py
        ├── repositories/user_repository.py
        ├── clients/
        │   ├── notification_client_interface.py
        │   └── notification_http_client.py
        ├── services/user_service.py
        └── controllers/user_controller.py
```

---

## Instalação e Execução (Windows PowerShell)

### 1. Criar ambiente virtual e instalar dependências

Na raiz do repositório (`users-notifications-microservices`):

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r notifications-service\requirements.txt
.\.venv\Scripts\python.exe -m pip install -r users-service\requirements.txt
```

### 2. Subir os dois microsserviços em terminais independentes

**Terminal 1 — `notifications-service` (Porta `8002`):**
```powershell
cd notifications-service
..\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8002 --reload
```
- Swagger UI: http://127.0.0.1:8002/docs

**Terminal 2 — `users-service` (Porta `8001`):**
```powershell
cd users-service
..\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8001 --reload
```
- Swagger UI: http://127.0.0.1:8001/docs

---

## Roteiro de Demonstração Prática

### Cenário 1 — Comunicação Normal (Ambos ONLINE)

1. Cadastrar usuário no `users-service` (`http://127.0.0.1:8001/docs` → `POST /users`):
```powershell
curl.exe -X POST "http://127.0.0.1:8001/users" `
  -H "Content-Type: application/json" `
  -d "{\"name\": \"Cleiton Mizael\", \"email\": \"cleiton@example.com\", \"phone\": \"+5581999990001\", \"preferred_channel\": \"EMAIL\"}"
```
- **Esperado:** `HTTP 201 Created`, `notification_status: "ENVIADA"`, `notification_id: 1`, `warning: null`.

2. Confirmar registro no banco isolado do `notifications-service` (`http://127.0.0.1:8002/docs` → `GET /notifications`):
```powershell
curl.exe -X GET "http://127.0.0.1:8002/notifications"
```
- **Esperado:** Registro persistido com `strategy_used: "EmailNotificationStrategy"`.

### Cenário 2 — Tolerância a Falhas (`notifications-service` OFFLINE)

1. Encerre o Terminal 1 (`notifications-service`) com `Ctrl + C`.
2. Cadastre um novo usuário no `users-service` (canal `SMS`):
```powershell
curl.exe -X POST "http://127.0.0.1:8001/users" `
  -H "Content-Type: application/json" `
  -d "{\"name\": \"Pedro Davi\", \"email\": \"pedro@example.com\", \"phone\": \"+5581999990002\", \"preferred_channel\": \"SMS\"}"
```
- **Esperado:** `HTTP 201 Created`, usuário persistido normalmente em `users.db` com `notification_status: "PENDENTE_ENVIO"` e campo `warning` preenchido.

### Cenário 3 — Recuperação via Retry (`POST /users/{user_id}/retry-notification`)

1. Suba novamente o Terminal 1 (`notifications-service` na porta `8002`).
2. Reenvie a notificação pendente do usuário ID `2`:
```powershell
curl.exe -X POST "http://127.0.0.1:8001/users/2/retry-notification"
```
- **Esperado:** `HTTP 200 OK`, `notification_status` atualizado para `"ENVIADA"` e execução de `SmsNotificationStrategy` registrada em `notifications.db`.
