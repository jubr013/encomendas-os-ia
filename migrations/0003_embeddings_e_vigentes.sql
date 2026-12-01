-- Vetores do gemini-embedding-2 com 768 posições. O tipo fica em public, onde está a extensão.
ALTER TABLE trechos ADD COLUMN embedding public.vector(768) NOT NULL;

-- A busca consulta só a versão mais recente de cada arquivo: o documento de maior id na origem.
CREATE VIEW trechos_vigentes AS
SELECT t.id, t.documento_id, d.origem, d.titulo, t.ordem, t.conteudo, t.embedding
FROM trechos t
JOIN documentos d ON d.id = t.documento_id
WHERE d.id = (SELECT max(outro.id) FROM documentos outro WHERE outro.origem = d.origem);
