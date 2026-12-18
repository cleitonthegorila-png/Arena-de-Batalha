# Versao para navegador

Instale as dependencias no Python usado para compilar:

```powershell
py -m pip install pygbag pygame-ce
```

Execute `build_web.bat` nesta pasta. O site gerado fica em `build\web`; publique
o conteudo dessa pasta em um servidor estatico. O script ativa UTF-8 para evitar
falhas de leitura do `main.py` no Windows.
