import { useState } from 'react';
import { Disciplinas } from './Disciplinas.tsx';
import { Efeito } from './Efeito.tsx';
import { Geral } from './Geral.tsx';
import { Vagas } from './Vagas.tsx';

const ABAS = [
  { nome: 'Visão geral', Tela: Geral },
  { nome: 'Por disciplina', Tela: Disciplinas },
  { nome: 'Efeito do pré-requisito', Tela: Efeito },
  { nome: 'Vagas', Tela: Vagas },
];

export function App() {
  const [aba, setAba] = useState(0);
  const { Tela } = ABAS[aba];
  return (
    <main>
      <h1>Quantos alunos cada disciplina vai ter?</h1>
      <p className="abertura">
        Previsão de matrículas em disciplinas de graduação, com dados abertos da UFRN. A ideia testada: a procura pelos <strong>pré-requisitos</strong> ajuda a prever a procura pela disciplina.
      </p>
      <nav aria-label="Seções">
        {ABAS.map((a, i) => (
          <button key={a.nome} aria-current={i === aba ? 'page' : undefined} onClick={() => setAba(i)}>{a.nome}</button>
        ))}
      </nav>
      <Tela />
      <footer>
        Estudo retrospectivo, com dados de dados.ufrn.br. Nenhuma previsão foi usada pela universidade.{' '}
        <a href="https://luciocruzmoraes.github.io/projetos/previsao-de-demanda">Sobre o projeto</a>{' · '}
        <a href="https://github.com/luciocruzmoraes/previsao-demanda-prerequisitos">Código</a>
      </footer>
    </main>
  );
}
