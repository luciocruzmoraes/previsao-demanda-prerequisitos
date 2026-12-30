type Linha = { nome: string; valor: number; texto: string; cor: string };

/** Barras horizontais com o valor escrito ao lado. */
export function Barras({ linhas }: { linhas: Linha[] }) {
  const maximo = Math.max(...linhas.map((l) => l.valor));
  return (
    <div className="barras largas">
      {linhas.map((l) => (
        <div className="linha" key={l.nome}>
          <span className="rotulo">{l.nome}</span>
          <span className="trilho"><span className="barra" style={{ width: `${(l.valor / maximo) * 100}%`, background: l.cor }} /></span>
          <b>{l.texto}</b>
        </div>
      ))}
    </div>
  );
}
