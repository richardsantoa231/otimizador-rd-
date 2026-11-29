<p align="center">
  <img src="assets/logo.png" alt="sillencez - vem pedir socorro" width="640">
</p>

# RD OTIMIZAÇÕES — Cyber Neon 4.3 GOLD

Central de controle para Windows, com visual neon, que monitora o sistema em tempo real e executa seus próprios scripts de otimização com um clique.

## Recursos

- **Monitoramento em tempo real:** uso de CPU, RAM, GPU e disco, com gráfico e temperatura (CPU e GPU, quando o hardware e o driver informam).
- **Detecção de GPU:** identifica placas NVIDIA, AMD e Intel pelo Windows.
- **Execução de scripts:** roda tudo de uma vez ou por categoria (`BAT`, `CMD`, `PY`, `EXE`, `REG`, `TXT`), com barra de progresso e botão para cancelar.
- **Log de atividades:** mostra o resultado de cada arquivo na tela e grava tudo em `logs/historico.txt`.
- **Atalhos:** botões para abrir as pastas `scripts`, `logs` (histórico) e `assets` (imagens).

## Estrutura do projeto

```
otimizador-rd-/
├── source/
│   └── app.py          # o aplicativo
├── scripts/            # um tipo de arquivo por pasta (o app busca em todas)
│   ├── BAT/            # 7 scripts: limpeza, latência, memória e HDD
│   ├── CMD/            # +FPS, OTIMIZAR-INTERNET
│   ├── REG/            # 14 ajustes de registro
│   ├── EXE/            # 10AppsManager, Cleano
│   └── Python/
├── logs/               # historico.txt é criado aqui
├── assets/             # imagens
└── README.md
```

As pastas ausentes são criadas automaticamente quando o app abre.

## Requisitos

- Windows 10 ou 11 (os scripts usam `cmd.exe`, `reg.exe` e PowerShell; nada depende do `wmic`, que foi descontinuado)
- Python 3 com Tkinter (já vem na instalação padrão do Python para Windows)
- [`psutil`](https://pypi.org/project/psutil/) para o monitoramento de CPU, RAM e disco

```bash
pip install psutil
```

## Como usar

1. Coloque seus scripts dentro de `scripts/` (por exemplo, `.bat` em `scripts/BAT/`).
2. Inicie o app:

   ```bash
   python source/app.py
   ```

   O Windows vai pedir permissão de administrador (UAC). Aceite: sem ela, os scripts que alteram o sistema falham com "Acesso negado". Se recusar, o app abre mesmo assim e avisa no log.

3. Clique em **EXECUTAR TUDO** ou escolha uma categoria. Use **CANCELAR EXECUÇÃO** para interromper.

Os scripts rodam sem teclado: `pause` e perguntas (`set /p`, `input()`) não travam o app. Erros longos aparecem no log só pelas últimas linhas, para o `historico.txt` não crescer sem limite.

### O que cada tipo de arquivo faz

| Tipo | Ação |
|------|------|
| `.bat` / `.cmd` | Executado com `cmd.exe` (limite de 5 minutos) |
| `.py` | Executado com o mesmo Python do app (limite de 5 minutos) |
| `.reg` | Importado no registro do Windows com `reg import` |
| `.exe` | Iniciado como programa separado |
| `.txt` | Aberto no programa padrão |

## Avisos

- Os programas em `scripts/EXE/` são de terceiros e não foram verificados por antivírus. Confira cada um antes de usar, por exemplo pelo SHA-256 no VirusTotal:
  - `10AppsManager.exe`: `ef332c8054f7244ead227333dfaf4738e51366a67003ed9a257628575c94df40`
  - `Cleano.exe`: `d269bdd091505d90722c6100b046959a2691c24a4e1d4f70e2a161056b7c9e3d` (empacotado, não dá para inspecionar por dentro)
- `DIMINUIR-IMPUT-LAG.bat` desliga o Hyper-V (`hypervisorlaunchtype off`), o que afeta WSL2, Docker e Windows Sandbox. Reinicie o PC depois de rodar.
- Scripts `.reg`, `.bat` e `.exe` alteram o sistema. Rode apenas arquivos que você conhece e confia, e faça um ponto de restauração antes de aplicar mudanças.
- Alguns scripts podem exigir que o app seja aberto como administrador.
- A temperatura e o uso da GPU dependem da telemetria do driver e podem aparecer como `N/D`.

## Versão

CYBER NEON 4.3 GOLD

- **Limpeza:** `LIMPEZA-COMPLETA.bat` substitui seis scripts de limpeza repetidos (`ClearTemp`, `DELETAR-ARQUIVOS-TEMPORARIOS`, `Limpador de Cache`, `LIMPAR PC`, `LIMPEZA 01` e `LIMPEZA 02`), que usavam comandos do Windows 9x/XP. A versão antiga deles continua no histórico do Git.
- **Compatibilidade:** `OTIMIZAR-MEMORIA.bat` troca o `wmic` por PowerShell.
- **App:** pede administrador ao abrir e não trava com scripts que esperam teclado.
