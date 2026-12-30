import { useEffect, useId, useMemo, useState } from 'react';
import { carregarDisciplinas, METODOS, nomeDo, numero, type Catalogo, type Disciplina } from './dados.ts';

const semAcento = (t: string) => t.normalize('NFD').replace(/\p{M}/gu, '').toLowerCase();

export function Disciplinas() {
  const [catalogo, setCatalogo] = useState<Catalogo | null>(null);
  const [falhou, setFalhou] = useState(false);
  const [codigo, setCodigo] = useState('FIS0312');
  const [rival, setRival] = useState('media_movel');

  const buscar = () => { setFalhou(false); carregarDisciplinas().then(setCatalogo, () => setFalhou(true)); };
  useEffect(buscar, []);

  if (falhou) return <p className="quadro nota">Não foi possível carregar as disciplinas. <button className="turma" onClick={buscar}>Tentar de novo</button></p>;
  if (!catalogo) return <p className="suave" role="status">Carregando as disciplinas…</p>;

  const d = catalogo.disciplinas.find((x) => x.codigo === codigo) ?? catalogo.disciplinas[0];
  const nosso = d.erros.RF_pre;
  const outro = d.erros[rival];
  return (
    <>
      <h2>{d.codigo} · {d.nome}</h2>
      <div className="controles">
        <Busca lista={catalogo.disciplinas} aoEscolher={setCodigo} />
        <label>Comparar com
          <select value={rival} onChange={(e) => setRival(e.target.value)}>
            {METODOS.filter((m) => m !== 'RF_pre').map((m) => <option key={m} value={m}>{nomeDo(m)}</option>)}
          </select>
        </label>
      </div>
      <p className="suave">{d.unidade} · {d.semestres.length} {d.semestres.length === 1 ? 'semestre avaliado' : 'semestres avaliados'}, de 16 no teste.</p>
      <div className="cartoes">
        <div className="quadro"><span>Matrículas por semestre</span><strong>{numero(d.matriculas.reduce((s, v) => s + v, 0) / d.matriculas.length, 1)}</strong><small>média</small></div>
        <div className="quadro"><span>Erro médio do modelo</span><strong>{numero(nosso, 1)}</strong><small>{nomeDo('RF_pre')}</small></div>
        <div className="quadro"><span>Erro médio da comparação</span><strong>{numero(outro, 1)}</strong><small>{nomeDo(rival)}</small></div>
      </div>
      <Linhas eixo={catalogo.eixo} d={d} rival={rival} />
      <p className="quadro nota">
        {Math.abs(nosso - outro) < 0.05 ? 'Nesta disciplina, os dois métodos praticamente empatam.'
          : <>Nesta disciplina, quem errou menos foi: <strong>{nomeDo(nosso < outro ? 'RF_pre' : rival)}</strong></>}
      </p>
      <p className="suave">Não há teste entre 2020 e 2023, por falhas na coleta e pela suspensão das aulas. Um semestre também fica vazio se a disciplina não foi ofertada ou não tinha histórico suficiente para a previsão.</p>
    </>
  );
}

function Busca({ lista, aoEscolher }: { lista: Disciplina[]; aoEscolher: (codigo: string) => void }) {
  const id = useId();
  const [texto, setTexto] = useState('');
  const [ativa, setAtiva] = useState(0);
  const indice = useMemo(() => lista.map((d) => semAcento(`${d.codigo} ${d.nome}`)), [lista]);
  const palavras = semAcento(texto).split(/\s+/).filter(Boolean);
  const achadas = palavras.length ? lista.filter((_, i) => palavras.every((p) => indice[i].includes(p))).slice(0, 8) : [];
  const escolher = (d: Disciplina) => { aoEscolher(d.codigo); setTexto(''); setAtiva(0); };
  return (
    <div className="busca">
      <label htmlFor={id}>Buscar entre {numero(lista.length)} disciplinas</label>
      <input id={id} type="search" placeholder="Código ou nome" autoComplete="off" value={texto}
        role="combobox" aria-expanded={palavras.length > 0} aria-controls={`${id}l`} aria-autocomplete="list"
        aria-activedescendant={achadas.length ? `${id}${ativa}` : undefined}
        onChange={(e) => { setTexto(e.target.value); setAtiva(0); }}
        onKeyDown={(e) => {
          if (e.key === 'Escape') setTexto('');
          if (!achadas.length) return;
          if (e.key === 'ArrowDown' || e.key === 'ArrowUp') {
            e.preventDefault();
            setAtiva((ativa + (e.key === 'ArrowDown' ? 1 : achadas.length - 1)) % achadas.length);
          }
          if (e.key === 'Enter') escolher(achadas[ativa]);
        }} />
      {palavras.length > 0 && (
        <ul id={`${id}l`} role="listbox" className="achadas">
          {achadas.map((d, i) => (
            <li key={d.codigo} id={`${id}${i}`} role="option" aria-selected={i === ativa} onMouseEnter={() => setAtiva(i)} onClick={() => escolher(d)}>
              <strong>{d.codigo}</strong> {d.nome}
            </li>
          ))}
          {achadas.length === 0 && <li className="suave">Nenhuma disciplina encontrada.</li>}
        </ul>
      )}
    </div>
  );
}

const LARGURA = 760, ALTURA = 380, ESQUERDA = 48, TOPO = 14, BASE = 310;

/** Marcas do eixo em números redondos: 0, 50, 100... */
function marcas(maximo: number) {
  const bruto = Math.max(maximo, 1) / 4;
  const potencia = 10 ** Math.floor(Math.log10(bruto));
  const passo = Math.max(1, [1, 2, 5, 10].find((n) => n * potencia >= bruto)! * potencia);
  return Array.from({ length: Math.ceil(maximo / passo) + 1 }, (_, i) => i * passo);
}

function Linhas({ eixo, d, rival }: { eixo: string[]; d: Disciplina; rival: string }) {
  const [ativo, setAtivo] = useState<number | null>(null);
  const series = [
    { nome: 'Matrículas reais', valores: d.matriculas, cor: 'var(--texto)', traco: undefined, casas: 0 },
    { nome: nomeDo('RF_pre'), valores: d.previsoes.RF_pre, cor: 'var(--azul)', traco: undefined, casas: 1 },
    { nome: nomeDo(rival), valores: d.previsoes[rival], cor: 'var(--verde)', traco: '6 4', casas: 1 },
  ];
  const guias = marcas(Math.max(...series.flatMap((s) => s.valores)));
  const passo = (LARGURA - ESQUERDA - 24) / (eixo.length - 1);
  const x = (i: number) => ESQUERDA + 12 + i * passo;
  const y = (v: number) => BASE - (v / guias[guias.length - 1]) * (BASE - TOPO);
  /** Só liga semestres vizinhos: um semestre vazio quebra a linha. */
  const caminho = (v: number[]) => d.semestres.map((s, i) => `${i > 0 && d.semestres[i - 1] === s - 1 ? 'L' : 'M'}${x(s)} ${y(v[i])}`).join('');
  const k = ativo === null ? -1 : d.semestres.indexOf(ativo);
  return (
    <section className="quadro">
      <p className="chaves" aria-live="polite">
        {series.map((s, i) => <span key={i}><svg width="26" height="10" aria-hidden="true"><line x1="0" x2="26" y1="5" y2="5" stroke={s.cor} strokeWidth="2.5" strokeDasharray={s.traco} /></svg>{s.nome}{k >= 0 && <b>{numero(s.valores[k], s.casas)}</b>}</span>)}
        {k >= 0 && <span className="suave">em {eixo[ativo!]}</span>}
      </p>
      <div className="rolagem">
        <svg viewBox={`0 0 ${LARGURA} ${ALTURA}`} className="pontos" role="img" aria-label={`Matrículas reais e previstas de ${d.nome} por semestre. Os valores estão na tabela abaixo.`} onMouseLeave={() => setAtivo(null)}>
          {guias.map((v) => <g key={v}><line x1={ESQUERDA} x2={LARGURA - 8} y1={y(v)} y2={y(v)} className="guia" /><text x={ESQUERDA - 8} y={y(v) + 4} textAnchor="end">{numero(v)}</text></g>)}
          {eixo.map((s, i) => <text key={s} transform={`translate(${x(i) + 4} ${BASE + 18}) rotate(-45)`} textAnchor="end">{s}</text>)}
          {ativo !== null && <line x1={x(ativo)} x2={x(ativo)} y1={TOPO} y2={BASE} stroke="var(--suave)" />}
          {[...series].reverse().map((s, j) => (
            <g key={j}>
              <path d={caminho(s.valores)} fill="none" stroke={s.cor} strokeWidth="2.5" strokeDasharray={s.traco} />
              {s.valores.map((v, i) => <circle key={i} cx={x(d.semestres[i])} cy={y(v)} r="4.5" fill={s.cor} stroke="var(--superficie)" strokeWidth="1.5" />)}
            </g>
          ))}
          {d.semestres.map((s) => <rect key={s} x={x(s) - passo / 2} y={TOPO} width={passo} height={BASE - TOPO} fill="transparent" onMouseEnter={() => setAtivo(s)} onClick={() => setAtivo(s)} />)}
        </svg>
      </div>
      <details>
        <summary>Ver tabela</summary>
        <div className="rolagem">
          <table>
            <thead><tr><th>Semestre</th>{series.map((s, i) => <th key={i}>{s.nome}</th>)}</tr></thead>
            <tbody>{d.semestres.map((s, i) => <tr key={s}><td>{eixo[s]}</td>{series.map((r, j) => <td key={j}>{numero(r.valores[i], r.casas)}</td>)}</tr>)}</tbody>
          </table>
        </div>
      </details>
    </section>
  );
}
