# Guia para Configuração e Execução Local do Projeto de Rateio no VSCode

Este guia detalha os passos para configurar e executar o projeto de sistema de rateio em seu ambiente local utilizando o Visual Studio Code (VSCode).

## 1. Pré-requisitos

Antes de começar, garanta que você tenha os seguintes softwares instalados em sua máquina:

*   **Python**: Versão 3.9 ou superior. Você pode baixar em [python.org](https://www.python.org/downloads/). Durante a instalação no Windows, marque a opção "Add Python to PATH".
*   **Visual Studio Code**: Um editor de código-fonte. Você pode baixar em [code.visualstudio.com](https://code.visualstudio.com/).
*   **Git (Opcional, mas recomendado)**: Para clonar o projeto, se ele estiver em um repositório Git. Caso tenha recebido os arquivos como um .zip, pode pular esta parte.

## 2. Obtendo o Código do Projeto

Você mencionou que já baixou os arquivos. Certifique-se de que todos os arquivos e pastas do projeto (`rateio_app`, incluindo `src`, `templates`, `requirements.txt`, etc.) estejam em um diretório em seu computador. Por exemplo, `C:\Projetos\rateio_app` ou `/home/seu_usuario/projetos/rateio_app`.

## 3. Estrutura do Projeto (Visão Geral)

Ao abrir a pasta `rateio_app` no VSCode, você verá uma estrutura similar a esta:

```
rateio_app/
├── requirements.txt       # Lista de dependências Python
├── src/                   # Código fonte principal da aplicação
│   ├── __init__.py
│   ├── main.py            # Ponto de entrada da aplicação Flask
│   ├── models.py          # Definições dos modelos do banco de dados (SQLAlchemy)
│   ├── extensions.py      # Configuração de extensões Flask (como SQLAlchemy)
│   ├── routes/            # Arquivos com as rotas da aplicação
│   │   ├── __init__.py
│   │   ├── user_routes.py
│   │   ├── cost_item_routes.py
│   │   └── rateio_routes.py
│   ├── static/            # Arquivos estáticos (CSS, JavaScript, imagens)
│   │   └── style.css
│   └── templates/         # Templates HTML (Jinja2)
│       ├── base.html
│       ├── index.html
│       ├── manage_users.html
│       ├── manage_cost_items.html
│       ├── manage_associations.html
│       └── view_rateio.html
└── instance/              # Será criada automaticamente para o arquivo do banco de dados
    └── rateio.db          # Arquivo do banco de dados SQLite (criado na primeira execução)
```

## 4. Configurando um Ambiente Virtual (Altamente Recomendado)

Um ambiente virtual isola as dependências do seu projeto, evitando conflitos com outros projetos Python em seu sistema.

1.  **Abra o VSCode**.
2.  Vá em `File > Open Folder...` (ou `Arquivo > Abrir Pasta...`) e selecione a pasta raiz do projeto (a pasta `rateio_app` que você baixou).
3.  **Abra um novo terminal no VSCode**: Vá em `Terminal > New Terminal` (ou `Terminal > Novo Terminal`).
4.  **Crie o ambiente virtual**: No terminal do VSCode, dentro da pasta `rateio_app`, execute o comando:
    ```bash
    python -m venv venv
    ```
    Isso criará uma pasta chamada `venv` dentro de `rateio_app`.

5.  **Ative o ambiente virtual**:
    *   **No Windows (PowerShell/CMD)**:
        ```powershell
        .\venv\Scripts\Activate.ps1
        ```
        (Se estiver usando Command Prompt, o comando é `venv\Scripts\activate.bat`)
        Se a execução de scripts estiver desabilitada no PowerShell, você pode precisar executar `Set-ExecutionPolicy Unrestricted -Scope Process` antes.
    *   **No macOS ou Linux (bash/zsh)**:
        ```bash
        source venv/bin/activate
        ```
    Após a ativação, você verá `(venv)` no início do prompt do seu terminal.

6.  **Selecione o interpretador Python no VSCode**: Pressione `Ctrl+Shift+P` para abrir a paleta de comandos, digite "Python: Select Interpreter" e escolha o interpretador Python que está dentro da pasta `venv` (ex: `.\[venv_path]\python.exe` ou `./[venv_path]/python`).

## 5. Instalando as Dependências

Com o ambiente virtual ativo no terminal do VSCode, navegue até a pasta `rateio_app` (se já não estiver lá) e instale as bibliotecas Python necessárias listadas no arquivo `requirements.txt`:

```bash
pip install -r requirements.txt
```

## 6. Configuração do Banco de Dados

O sistema utiliza SQLite, que é um banco de dados baseado em arquivo. Nenhuma configuração manual complexa é necessária.

*   O arquivo do banco de dados, chamado `rateio.db`, será criado automaticamente na primeira vez que você executar a aplicação.
*   Ele será salvo dentro de uma pasta chamada `instance`, que também será criada automaticamente dentro da pasta `src` (ou seja, em `rateio_app/src/instance/rateio.db`).

## 7. Executando a Aplicação Flask

1.  Certifique-se de que seu ambiente virtual (`venv`) ainda está ativo no terminal do VSCode.
2.  Navegue até a pasta `src` do projeto, pois o `main.py` está lá:
    ```bash
    cd src
    ```
3.  Execute o arquivo `main.py` para iniciar o servidor Flask:
    ```bash
    python main.py
    ```
    (Se o comando `python` não funcionar ou apontar para uma versão antiga do Python (Python 2), tente `python3 main.py`)

4.  Após a execução, você verá mensagens no terminal indicando que o servidor está rodando. Geralmente, algo como:
    ```
     * Serving Flask app 'main'
     * Debug mode: off
     * Running on http://127.0.0.1:5000
    Press CTRL+C to quit
    ```
5.  Abra seu navegador de internet (Chrome, Firefox, etc.) e acesse o endereço: `http://127.0.0.1:5000`

Você deverá ver a página inicial do sistema de rateio.

## 8. Solução de Problemas Comuns

*   **Erro: `ModuleNotFoundError: No module named 'flask'` (ou outro módulo)**
    *   **Causa**: O Python não está encontrando as bibliotecas instaladas.
    *   **Solução**: 
        1.  Verifique se o ambiente virtual (`venv`) está ativo. Você deve ver `(venv)` no seu terminal.
        2.  Se estiver ativo, tente reinstalar as dependências: `pip install -r requirements.txt`.
        3.  No VSCode, certifique-se de que o interpretador Python selecionado é o do seu ambiente virtual (`venv`).

*   **Erro: `Address already in use` ou `Port 5000 is in use`**
    *   **Causa**: Outro programa já está utilizando a porta 5000, que é a porta padrão do Flask.
    *   **Solução 1 (Parar o processo existente)**:
        *   **Windows**: Abra o Prompt de Comando como administrador e use `netstat -ano | findstr :5000` para encontrar o PID (Process ID) do programa usando a porta. Depois, use `taskkill /PID <PID_DO_PROCESSO> /F`.
        *   **macOS/Linux**: No terminal, use `sudo lsof -i :5000` para encontrar o PID. Depois, use `sudo kill -9 <PID_DO_PROCESSO>`.
    *   **Solução 2 (Rodar o Flask em outra porta)**:
        1.  Abra o arquivo `rateio_app/src/main.py`.
        2.  Encontre a linha `app.run(debug=False, host='0.0.0.0')` (ou similar, perto do final do arquivo).
        3.  Altere para especificar uma porta diferente, por exemplo, 5001: `app.run(debug=False, host='0.0.0.0', port=5001)`.
        4.  Salve o arquivo e tente rodar `python main.py` novamente. Acesse no navegador usando a nova porta (ex: `http://127.0.0.1:5001`).

*   **Problemas com caminhos de arquivo ou o comando `python` não é reconhecido**
    *   **Causa**: O Python pode não estar configurado corretamente nas variáveis de ambiente do seu sistema, ou você está executando comandos na pasta errada.
    *   **Solução**:
        1.  Certifique-se de que o Python foi adicionado ao PATH durante a instalação.
        2.  Verifique se você está no diretório correto no terminal antes de executar os comandos (ex: na pasta `rateio_app` para criar/ativar `venv` e instalar dependências, e na pasta `rateio_app/src` para rodar `python main.py`).

*   **VSCode não reconhece o ambiente virtual automaticamente**
    *   **Solução**: Pressione `Ctrl+Shift+P`, digite "Python: Select Interpreter" e escolha manualmente o Python de dentro da sua pasta `venv`.

## 9. Dicas Adicionais para o VSCode

*   **Extensões Úteis**: Considere instalar a extensão oficial "Python" da Microsoft no VSCode. Ela oferece linting, debugging, intellisense, e mais.
*   **Terminal Integrado**: Use o terminal integrado do VSCode (`Terminal > New Terminal`) para todos os comandos. Isso ajuda a manter tudo no mesmo lugar e garante que o VSCode esteja ciente do ambiente ativo.

Se você seguir estes passos, deverá conseguir executar o projeto localmente. Caso encontre outros erros, tente copiar a mensagem de erro completa para buscar soluções online ou, se precisar de mais ajuda, pode me informar aqui (lembrando da questão dos créditos).

