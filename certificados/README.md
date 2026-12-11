# Certificados da ML Convergência Digital: verificação de autenticidade

Cada certificado emitido pela ML Convergência Digital traz impresso o SHA-256 do seu registro de emissão. O registro é um arquivo JSON com os dados do certificado: destinatário, curso, conteúdo programático, período, carga horária, data de emissão e signatários. O hash desse arquivo foi ancorado na blockchain do Bitcoin pelo protocolo [OpenTimestamps](https://opentimestamps.org), e a prova correspondente é o arquivo `.ots` guardado ao lado do registro.

A prova demonstra que o registro existia na data do bloco em que foi ancorado e que não foi alterado desde então. Ela não demonstra autoria: a autoria decorre das assinaturas apostas no certificado.

## Certificados emitidos

| Certificado | Destinatário | Emissão | SHA-256 do registro | Prova |
|---|---|---|---|---|
| [Curso Avançado de Escrita Jurídica AI and Human Friendly](2026-12-11-pimenta-honorato-escrita-juridica/) | Pimenta Honorato Advogados | 11/12/2026 | `4a257294132a59c42bc5fee77c9dcf561d8754548014a9f565626fe8e65037ed` | confirmada no bloco Bitcoin nº 979.718 (11/12/2026, 19h52 UTC) |
| [Inteligência Artificial para o Setor Jurídico, nível 1 (IAADV)](2026-12-11-pimenta-honorato-iaadv-nivel-1/) | Pimenta Honorato Advogados | 11/12/2026 | `0683e00a5ae1fb3465b2ff8403799100ffa89625cdef4116027681c34f33936c` | confirmada no bloco Bitcoin nº 979.718 (11/12/2026, 19h52 UTC) |

As duas provas estão completas: o arquivo `.ots` de cada certificado já contém o caminho até a merkle root do bloco 979.718 do Bitcoin (e também do bloco 979.720), e a verificação não depende mais dos servidores de calendário.

## Como verificar

1. Anote o SHA-256 impresso no certificado, abaixo das assinaturas.
2. Abra a pasta do certificado nesta página e baixe os dois arquivos: o registro (`.json`) e a prova (`.json.ots`). Baixe pelo botão de download do arquivo (*raw*), sem copiar e colar o texto, porque qualquer alteração de um único byte muda o hash.
3. Calcule o SHA-256 do registro e confira se é igual ao impresso:
   - Linux: `sha256sum registro-escrita-juridica.json`
   - macOS: `shasum -a 256 registro-escrita-juridica.json`
   - Windows (PowerShell): `Get-FileHash registro-escrita-juridica.json -Algorithm SHA256`
4. Em [opentimestamps.org](https://opentimestamps.org), arraste o arquivo `.ots` para a área de verificação e, quando a página pedir, o arquivo `.json`. A página informa o bloco do Bitcoin e a data atestada.

Quem mantém um nó Bitcoin Core pode verificar sem depender de nenhum site, com o cliente oficial: `pip install opentimestamps-client` e `ots verify registro-escrita-juridica.json.ots`, com o `.json` na mesma pasta.

## Formato do registro

O registro é JSON canônico: codificação UTF-8, chaves em ordem alfabética, sem espaços nem quebras de linha. O hash é calculado sobre os bytes do arquivo tal como está aqui. Reformatar o JSON, mesmo sem mudar o conteúdo, produz outro hash; por isso a verificação deve usar o arquivo original.
