import { Barras } from './Barras.tsx';
import { numero, resumo } from './dados.ts';

const NOMES = ['1 (quase não mudou)', '2', '3', '4', '5 (mudou muito)'];
const ganhos = resumo.faixas.map((f) => f.ganho);

export function Efeito() {
  return (
    <>
      <h2>Quanto o erro cai quando o modelo conhece os pré-requisitos</h2>
      <p>As previsões foram divididas em 5 grupos de tamanho parecido, conforme a mudança no número de alunos nos pré-requisitos desde a última oferta.</p>
      <section className="quadro nota">
        <p className="suave">Redução do erro do Random Forest, em %. Quanto maior, melhor.</p>
        <Barras linhas={resumo.faixas.map((f, i) => ({ nome: NOMES[i], valor: f.ganho, texto: `${numero(f.ganho, 1)}%`, cor: 'var(--azul)' }))} />
      </section>
      <p>Quando os pré-requisitos quase não mudam, o ganho é de só <strong>{numero(ganhos[0], 1)}%</strong>. Nos outros grupos, fica entre <strong>{numero(Math.min(...ganhos.slice(1)), 1)}%</strong> e <strong>{numero(Math.max(...ganhos), 1)}%</strong>.</p>
      <details className="quadro">
        <summary>Ver tabela</summary>
        <div className="rolagem">
          <table>
            <thead><tr><th>Grupo</th><th>Previsões</th><th>Erro sem pré-requisito</th><th>Erro com pré-requisito</th><th>Redução</th></tr></thead>
            <tbody>{resumo.faixas.map((f, i) => <tr key={i}><td>{NOMES[i]}</td><td>{numero(f.n)}</td><td>{numero(f.sem, 2)}</td><td>{numero(f.com, 2)}</td><td>{numero(f.ganho, 1)}%</td></tr>)}</tbody>
          </table>
        </div>
      </details>
    </>
  );
}
