# Tiuler — Sistema de Faturamento de Supermercado
**Desktop · Python 3.11+ · Tkinter · SQLite**

---

## Estrutura do Projeto

```
supermercado/
├── main.py                          ← Ponto de entrada
├── requirements.txt
├── README.md
│
├── database/
│   ├── __init__.py
│   └── models.py                    ← Schema SQLite + dados iniciais
│
├── controllers/
│   ├── __init__.py
│   └── vendas_controller.py         ← Toda a lógica de negócio
│
└── views/
    ├── __init__.py
    ├── tema.py                      ← Paleta de cores, fontes, formatação
    ├── widgets.py                   ← Componentes reutilizáveis
    ├── tela_dashboard.py            ← Dashboard com KPIs e gráficos
    ├── tela_pdv.py                  ← PDV / Caixa (faturamento)
    ├── tela_produtos.py             ← Gestão de produtos e estoque
    └── tela_vendas.py               ← Histórico de vendas + Clientes
```

---

## Instalação e Execução

### 1. Requisitos
- Python 3.11 ou superior
- O Tkinter já vem incluído no Python (não precisa instalar separado)

### 2. Ambiente virtual (recomendado)
```bash
python -m venv venv

# Windows:
venv\Scripts\activate

# Linux/Mac:
source venv/bin/activate
```

### 3. Instalar dependências
```bash
pip install -r requirements.txt
```

### 4. Executar
```bash
cd supermercado
python main.py
```

O banco de dados `supermercado.db` é criado automaticamente na pasta `database/`
com dados de demonstração (20 produtos, 8 categorias, 4 clientes).

---

## Funcionalidades

### PDV / Caixa
- Leitura por código de barras (campo Enter para confirmar)
- Busca de produto por nome em tempo real
- Edição de quantidade com duplo clique
- Seleção de cliente cadastrado
- Desconto por valor
- Formas de pagamento: Dinheiro, Multicaixa Express, Transferência, Crédito
- Cálculo de troco automático
- Comprovante de venda na tela

### Dashboard
- KPIs em tempo real: nº vendas, total faturado, ticket médio, alertas
- Gráfico de barras — faturamento por hora do dia
- Distribuição por forma de pagamento
- Top 5 produtos mais vendidos

### Produtos
- CRUD completo com categorias
- Alertas de estoque mínimo
- Filtro por nome, código e categoria
- Unidades: UN, KG, LT, MT, CX

### Vendas / Histórico
- Filtro por período (Hoje, 7 dias, 30 dias, datas personalizadas)
- Detalhe de cada fatura com itens
- Totais acumulados

### Clientes
- Cadastro com NIF (contribuinte angolano)
- Busca por nome, NIF ou telefone

---

## Migrar para PostgreSQL

Altere `DB_PATH` e `get_connection()` em `database/models.py`:

```python
import psycopg2
def get_connection():
    return psycopg2.connect(
        host="localhost", database="tiuler",
        user="postgres", password="senha"
    )
```

---

## Distribuição (gerar .exe)
```bash
pip install pyinstaller
pyinstaller --onefile --windowed --name Tiuler main.py
```
O executável ficará em `dist/Tiuler.exe`.

---

## Tecnologias
| Componente | Tecnologia |
|---|---|
| Linguagem | Python 3.11+ |
| Interface | Tkinter (nativo) |
| Banco de dados | SQLite 3 (arquivo local) |
| Tema visual | Customização manual via tk |
| Empacotamento | PyInstaller |

---

*Desenvolvido para uso em Angola · Moeda: Kwanza (Kz)*
