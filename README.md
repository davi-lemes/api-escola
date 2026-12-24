# API Escola

API REST para gestão escolar: professores, matérias, turmas, alunos, perfis e matrículas. Projeto de estudo desenvolvido com Python, FastAPI, SQLAlchemy e PostgreSQL.

## Tecnologias

- **Python 3.13+** e **FastAPI** para a API
- **SQLAlchemy** como ORM
- **PostgreSQL** como banco de dados
- **Pydantic** para validação dos dados
- **Uvicorn** como servidor

## Estrutura do Projeto
| Arquivo | Responsabilidade |
|---|---|
| `main.py` | Rotas e regras de negócio |
| `models.py` | Tabelas e relacionamentos |
| `schemas.py` | Validação dos dados e formato das respostas |
| `database.py` | Conexão com o PostgreSQL |
| `requirements.txt` | Dependências |

## Modelo de dados

```mermaid
erDiagram
    students ||--o| profiles : "possui"
    students ||--o{ enrollments : "faz"
    classes ||--o{ enrollments : "recebe"
    subjects ||--o{ classes : "é oferecida em"
    teachers ||--o{ classes : "dá aula em"

    students {
        int id PK
        string name
        string email UK
    }
    profiles {
        int id PK
        date birthdate
        string address
        int student_id FK, UK
    }
    teachers {
        int id PK
        string name
    }
    subjects {
        int id PK
        string name UK
        int workload
    }
    classes {
        int id PK
        int subject_id FK
        int teacher_id FK
        string semester
    }
    enrollments {
        int id PK
        int student_id FK
        int class_id FK
    }
```

### Matéria e turma são coisas diferentes

A **matéria** (`subjects`) é o que se ensina e é cadastrada uma única vez. A **turma** (`classes`) é a oferta dessa matéria por um professor em um semestre. O aluno se matricula na turma.

Dessa forma, a mesma matéria pode ter vários professores e voltar a ser ofertada em outros semestres sem duplicar o cadastro.

## Regras de negócio

- Um aluno não pode cursar a mesma matéria em duas turmas no mesmo semestre.
- Um aluno não pode se matricular duas vezes na mesma turma.
- Não há turmas repetidas (mesma matéria, professor e semestre).
- Cada aluno tem no máximo um perfil.
- O e-mail do aluno e o nome da matéria são únicos, sem diferenciar maiúsculas de minúsculas.
- Uma turma que já tem matrículas só pode trocar de professor; a matéria e o semestre não podem mudar.

## Validações

| Campo | Regra |
|---|---|
| Nomes | Não podem ser vazios |
| E-mail | Formato válido, salvo em minúsculas |
| Carga horária | Opcional; se informada, deve ser maior que zero |
| Semestre | Formato `AAAA/1` ou `AAAA/2` |
| Data de nascimento | Precisa estar no passado |

## Como executar

Você precisa ter o Python 3.13+ e o PostgreSQL instalados.

**1. Clone o repositório**

```bash
git clone https://github.com/davi-lemes/api-escola.git
cd api-escola
```

**2. Crie e ative o ambiente virtual**

```powershell
# Windows (PowerShell)
python -m venv venv
.\venv\Scripts\Activate.ps1
```

```bash
# Linux e macOS
python3 -m venv venv
source venv/bin/activate
```

**3. Instale as dependências**

```bash
pip install -r requirements.txt
```

**4. Crie o banco no PostgreSQL**

```sql
CREATE DATABASE db_escola;
```

**5. Configure a conexão**

Copie o arquivo `.env.example` para `.env` e informe seu usuário e senha, conforme o modelo abaixo:

```text
DATABASE_URL=postgresql+psycopg://usuario:senha@localhost:5432/db_escola
```

**6. Inicie a API**

```bash
uvicorn main:app --reload
```

As tabelas são criadas automaticamente. A documentação interativa fica em <http://127.0.0.1:8000/docs>.

## Endpoints

| Recurso | Criar | Listar | Atualizar |
|---|---|---|---|
| Professores | `POST /teachers/` | `GET /teachers/` | `PUT /teachers/{teacher_id}` |
| Matérias | `POST /subjects/` | `GET /subjects/` | `PUT /subjects/{subject_id}` |
| Alunos | `POST /students/` | `GET /students/` | `PUT /students/{student_id}` |
| Perfis | `POST /profiles/` | `GET /profiles/` | `PUT /profiles/{profile_id}` |
| Turmas | `POST /classes/` | `GET /classes/` | `PUT /classes/{school_class_id}` |
| Matrículas | `POST /enrollments/` | `GET /enrollments/` | - |

Para criar uma matrícula, cadastre antes o professor, a matéria, a turma e o aluno.

### Exemplo de requisição

`POST /classes/`

```json
{
  "subject_id": 1,
  "teacher_id": 1,
  "semester": "2027/1"
}
```

### Atualização de registros

As rotas `PUT` substituem o registro inteiro, então envie todos os campos, e não só os que mudaram. Se um campo opcional (`workload` ou `address`) ficar de fora, o valor salvo é apagado e passa a ser `null`.

As validações e regras de negócio da criação também valem na atualização.

Exemplo: trocar o professor de uma turma com `PUT /classes/1`

```json
{
  "subject_id": 1,
  "teacher_id": 2,
  "semester": "2027/1"
}
```

Matrículas não têm `PUT` por decisão de projeto: elas só ligam um aluno a uma turma, então mudar qualquer um dos dois equivale a uma nova matrícula. O caminho previsto é excluir a matrícula e criar outra.

### Dados relacionados nas respostas

Algumas rotas retornam os registros relacionados embutidos na resposta, sem precisar de outra requisição:

- `GET /students/`, `POST /students/` e `PUT /students/{student_id}` trazem o **perfil** do aluno (ou `null`, se ele ainda não tiver perfil).
- `GET /classes/`, `POST /classes/` e `PUT /classes/{school_class_id}` trazem a **matéria** e o **professor** da turma.

Exemplo de resposta de `GET /students/`:

```json
[
  {
    "name": "Maria Silva",
    "email": "maria@email.com",
    "id": 1,
    "profile": {
      "birthdate": "2005-04-10",
      "address": "Rua A, 123",
      "student_id": 1,
      "id": 1
    }
  }
]
```

Exemplo de resposta de `GET /classes/`:

```json
[
  {
    "subject_id": 1,
    "teacher_id": 1,
    "semester": "2027/1",
    "id": 1,
    "subject": { "name": "Matemática", "workload": 60, "id": 1 },
    "teacher": { "name": "João Souza", "id": 1 }
  }
]
```

### Códigos de resposta

| Código | Significado |
|---|---|
| `200` | Consulta ou atualização realizada com sucesso |
| `201` | Registro criado com sucesso |
| `404` | Registro (ou registro relacionado) não encontrado |
| `409` | Conflito com um registro ou regra existente |
| `422` | Dados inválidos |

## Próximos passos

- [ ] Buscar por `id`
- [x] Atualizar registros (exceto matrículas)
- [ ] Excluir registros

## Autor

**Davi Lemes** ([@davi-lemes](https://github.com/davi-lemes))