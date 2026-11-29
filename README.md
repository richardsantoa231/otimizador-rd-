# RD OTIMIZAÇÕES — Cyber Neon 4.2 GOLD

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
├── scripts/            # seus scripts (buscados em todas as subpastas)
│   ├── BAT/
│   ├── CMD/
│   ├── REG/
│   ├── EXE/
│   └── Python/
├── logs/               # historico.txt é criado aqui
├── assets/             # imagens
└── README.md
```

As pastas ausentes são criadas automaticamente quando o app abre.

## Requisitos

- Windows (os scripts `.bat`, `.cmd` e `.reg` usam `cmd.exe` e `reg.exe`)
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

3. Clique em **EXECUTAR TUDO** ou escolha uma categoria. Use **CANCELAR EXECUÇÃO** para interromper.

### O que cada tipo de arquivo faz

| Tipo | Ação |
|------|------|
| `.bat` / `.cmd` | Executado com `cmd.exe` (limite de 5 minutos) |
| `.py` | Executado com o mesmo Python do app (limite de 5 minutos) |
| `.reg` | Importado no registro do Windows com `reg import` |
| `.exe` | Iniciado como programa separado |
| `.txt` | Aberto no programa padrão |

## Avisos

- Scripts `.reg`, `.bat` e `.exe` alteram o sistema. Rode apenas arquivos que você conhece e confia, e faça um ponto de restauração antes de aplicar mudanças.
- Alguns scripts podem exigir que o app seja aberto como administrador.
- A temperatura e o uso da GPU dependem da telemetria do driver e podem aparecer como `N/D`.

## Versão

CYBER NEON 4.2 GOLD
