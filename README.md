# Quick Shortcuts

[![Python](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Qt](https://img.shields.io/badge/Qt-41CD52?logo=qt&logoColor=white)](https://www.qt.io/)
[![pywebview](https://img.shields.io/badge/pywebview-333333?logo=webkit&logoColor=white)](https://pywebview.flowrl.com/)
[![uv](https://img.shields.io/badge/uv-DE5FE9?logo=astral&logoColor=white)](https://docs.astral.sh/uv/)

Aplicação desktop desenvolvida em Python para **organizar, executar e monitorar comandos personalizados por meio de atalhos**. Permite configurar diferentes rotinas e aplicações a partir de uma interface local, com suporte à execução paralela de comandos e integração com a bandeja do sistema.

## Funcionalidades

- **Painel inicial:** visualização dos atalhos cadastrados e seus respectivos status em tempo real.
- **Execução de comandos:** iniciar e interromper comandos personalizados em diretórios específicos.
- **Monitoramento de logs:** acompanhar a saída dos processos, mantendo os registros ao navegar entre as telas.
- **Execução paralela:** permite executar comandos de diferentes atalhos simultaneamente.
- **Abertura rápida:** menu “Abrir” com endereço web no navegador, diretório no gerenciador de arquivos e, se habilitado no atalho, VS Code (`code .`).
- **Atalhos personalizados:** configurar nome, descrição, ícone, diretório de trabalho, endereço web e comandos.
- **Ícones personalizados:** utilização de ícones integrados ou imagens próprias.
- **Bandeja do sistema:** minimizar a aplicação, restaurar a janela, interromper processos em execução ou encerrar o programa.
- **Integração com o desktop:** instalação e remoção de atalho no menu de aplicativos.
- **Atalhos de teclado:** navegação e execução de ações por combinações de teclas.

## Tecnologias Utilizadas

| Tecnologia             | Aplicação                                           |
| ---------------------- | --------------------------------------------------- |
| Python                 | Lógica e gerenciamento da aplicação                 |
| pywebview              | Integração entre interface web e aplicação desktop  |
| Qt                     | Infraestrutura da janela e integração com o desktop |
| HTML, CSS e JavaScript | Construção da interface                             |
| uv                     | Gerenciamento de dependências e execução            |

## Como Executar Localmente

**Pré-requisitos:** Python e [uv](https://docs.astral.sh/uv/) instalados.

**1. Clone o repositório:**

```bash
git clone git@github.com:joao-rod/quick-shortcuts.git
cd quick-shortcuts
```

**2. Instale as dependências:**

```bash
uv sync
```

**3. Execute a aplicação:**

```bash
uv run quick-shortcuts
```

Para iniciar diretamente na bandeja do sistema:

```bash
uv run quick-shortcuts --hidden
```

## Requisitos do Sistema

Em distribuições Ubuntu, instale a seguinte dependência:

```bash
sudo apt install libxcb-cursor0
```

## Armazenamento de Dados

As configurações e os atalhos são armazenados localmente:

| Conteúdo                | Localização                                |
| ----------------------- | ------------------------------------------ |
| Atalhos e configurações | `~/.config/quick-shortcuts/shortcuts.json` |
| Ícones personalizados   | `~/.local/share/quick-shortcuts/icons/`    |

Os dados são mantidos localmente, sem necessidade de banco de dados ou serviço externo.