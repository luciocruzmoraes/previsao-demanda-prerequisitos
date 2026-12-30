import bruto from './resumo.json';

export type Metodo = keyof typeof bruto.metodos;
type Resumo = Omit<typeof bruto, 'periodos' | 'metodos'> & {
  metodos: Record<string, { nome: string; grupo: string }>;
  periodos: { nome: string; previsoes: number; disciplinas: number; erros: Record<string, number[]> }[];
};
export const resumo = bruto as unknown as Resumo;
export const METODOS = Object.keys(resumo.metodos);
export const nomeDo = (metodo: string) => resumo.metodos[metodo].nome;

export const CORES: Record<string, string> = { 'Referência': 'var(--neutro)', 'Só histórico': 'var(--verde)', 'Com pré-requisito': 'var(--azul)' };

export type Disciplina = {
  codigo: string; nome: string; unidade: string;
  /** Posição de cada semestre no eixo. */
  semestres: number[];
  matriculas: number[];
  previsoes: Record<string, number[]>;
  erros: Record<string, number>;
};
type Arquivo = { eixo: string[]; metodos: string[]; unidades: string[]; disciplinas: [string, string, number, number[], number[], number[][], number[]][] };
export type Catalogo = { eixo: string[]; disciplinas: Disciplina[] };

let pedido: Promise<Catalogo> | null = null;
/** Baixa as disciplinas uma vez só, quando a aba é aberta. */
export function carregarDisciplinas(): Promise<Catalogo> {
  pedido ??= fetch(`${import.meta.env.BASE_URL}disciplinas.json`)
    .then((r) => { if (!r.ok) throw new Error(String(r.status)); return r.json() as Promise<Arquivo>; })
    .then(({ eixo, metodos, unidades, disciplinas }) => ({
      eixo,
      disciplinas: disciplinas.map(([codigo, nome, unidade, semestres, matriculas, previsoes, erros]) => ({
        codigo, nome, unidade: unidades[unidade], semestres, matriculas,
        previsoes: Object.fromEntries(metodos.map((m, i) => [m, previsoes[i]])),
        erros: Object.fromEntries(metodos.map((m, i) => [m, erros[i]])),
      })),
    }))
    .catch((erro) => { pedido = null; throw erro; });
  return pedido;
}

export const numero = (v: number, casas = 0) => v.toLocaleString('pt-BR', { minimumFractionDigits: casas, maximumFractionDigits: casas, useGrouping: true });
