import { useState } from 'react';
import { Barras } from './Barras.tsx';
import { CORES, METODOS, numero, resumo } from './dados.ts';

export function Geral() {
  const [indice, setIndice] = useState(0);
  const p = resumo.periodos[indice];
  const mae = (m: string) => p.erros[m][0];
  const ordem = [...METODOS].sort((a, b) => mae(a) - mae(b));
  return (
    <>
      <h2>Erro médio de cada método</h2>
      <div className="controles">
        <div className="alternar" role="group" aria-label="Período de teste">
          {resumo.periodos.map((o, i) => <button key={o.nome} aria-pressed={i === indice} onClick={() => setIndice(i)}>{o.nome}</button>)}
        </div>
      </div>
      <div className="cartoes quatro">
        <div className="quadro"><span>Previsões avaliadas</span><strong>{numero(p.previsoes)}</strong></div>
        <div className="quadro"><span>Disciplinas</span><strong>{numero(p.disciplinas)}</strong></div>
        <div className="quadro"><span>Erro médio</span><strong>{numero(mae('RF_pre'), 2)}</strong><small>matrículas</small></div>
        <div className="quadro"><span>Redução do erro</span><strong>{numero((1 - mae('RF_pre') / mae('media_movel')) * 100, 1)}%</strong><small>contra a média móvel</small></div>
      </div>
      <p className="suave">Os dois últimos números são do Random Forest com pré-requisito.</p>
      <section className="quadro nota">
        <p className="suave">Em matrículas por disciplina e semestre (MAE). Quanto menor, melhor.</p>
        <p className="chaves">{Object.entries(CORES).map(([g, cor]) => <span key={g}><i style={{ background: cor }} />{g}</span>)}</p>
        <Barras linhas={ordem.map((m) => ({ nome: resumo.metodos[m].nome, valor: mae(m), texto: numero(mae(m), 2), cor: CORES[resumo.metodos[m].grupo] }))} />
      </section>
      <p>Com os pré-requisitos, o erro do Random Forest cai <strong>{numero((1 - mae('RF_pre') / mae('RF_proprio')) * 100, 1)}%</strong> neste período.</p>
      <details className="quadro">
        <summary>Ver tabela</summary>
        <div className="rolagem">
          <table>
            <thead><tr><th>Método</th><th>Grupo</th><th>Erro médio (MAE)</th><th>Erro sobre o total de matrículas (WAPE)</th></tr></thead>
            <tbody>{ordem.map((m) => <tr key={m}><td>{resumo.metodos[m].nome}</td><td>{resumo.metodos[m].grupo}</td><td>{numero(mae(m), 2)}</td><td>{numero(p.erros[m][1], 1)}%</td></tr>)}</tbody>
          </table>
        </div>
      </details>
    </>
  );
}
