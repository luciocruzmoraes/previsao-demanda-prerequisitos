import { Barras } from './Barras.tsx';
import { numero, resumo } from './dados.ts';

const plano = (m: string) => resumo.planos.find((p) => p.metodo === m)!;
const ufrn = plano('cap');
const modelo = plano('RF_pre');
const cor = (m: string) => (m === 'RF_pre' ? 'var(--azul)' : 'var(--neutro)');

export function Vagas() {
  return (
    <>
      <h2>E se as vagas fossem divididas pela previsão?</h2>
      <p>Simulação com o mesmo total de vagas da UFRN em cada semestre. Só muda a divisão entre as disciplinas.</p>
      <div className="cartoes duas">
        <div className="quadro"><span>Vagas faltantes com o modelo</span><strong>{numero(modelo.faltantes)}</strong><small className="bom">{numero((1 - modelo.faltantes / ufrn.faltantes) * 100, 1)}% a menos que no plano da UFRN</small></div>
        <div className="quadro"><span>Casos em que faltou vaga com o modelo</span><strong>{numero(modelo.estouro, 1)}%</strong><small className="ruim">{numero(modelo.estouro - ufrn.estouro, 1)} pontos a mais que no plano da UFRN</small></div>
      </div>
      <div className="dupla">
        <section className="quadro">
          <h3>Total de vagas faltantes</h3>
          <Barras linhas={resumo.planos.map((p) => ({ nome: p.nome, valor: p.faltantes, texto: numero(p.faltantes), cor: cor(p.metodo) }))} />
        </section>
        <section className="quadro">
          <h3>Casos em que faltou vaga</h3>
          <Barras linhas={resumo.planos.map((p) => ({ nome: p.nome, valor: p.estouro, texto: `${numero(p.estouro, 1)}%`, cor: cor(p.metodo) }))} />
        </section>
      </div>
      <p className="quadro nota">O modelo deixa menos vagas faltando no total, mas falta vaga em mais casos. A comparação também favorece a UFRN: a matrícula real já foi limitada pelas vagas que ela abriu.</p>
      <details className="quadro">
        <summary>Ver tabela</summary>
        <div className="rolagem">
          <table>
            <thead><tr><th>Plano</th><th>Vagas faltantes</th><th>Vagas ociosas</th><th>Casos em que faltou vaga</th></tr></thead>
            <tbody>{resumo.planos.map((p) => <tr key={p.metodo}><td>{p.nome}</td><td>{numero(p.faltantes)}</td><td>{numero(p.ociosas)}</td><td>{numero(p.estouro, 1)}%</td></tr>)}</tbody>
          </table>
        </div>
      </details>
      <p className="suave">Ficaram fora {resumo.semVagas} casos em que o portal não informou as vagas.</p>
    </>
  );
}
