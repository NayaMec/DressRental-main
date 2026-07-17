import { isValid, parseISO, format } from 'date-fns';
import groupBy from 'lodash/groupBy';
import orderBy from 'lodash/orderBy';

const currencyFormatter = new Intl.NumberFormat('pt-BR', {
  style: 'currency',
  currency: 'BRL'
});

const percentFormatter = new Intl.NumberFormat('pt-BR', {
  style: 'percent',
  minimumSignificantDigits: 2
});

export const formatCurrency = value => currencyFormatter.format(Number.isFinite(Number(value)) ?Number(value) : 0);

export const safeText = (value, fallback = '-') => {
  if (value === undefined || value === null || value === '') return fallback;
  if (typeof value === 'number' && Number.isNaN(value)) return fallback;
  return value;
};

export const shouldRenderAlert = message => Boolean(safeText(message, ''));

export const formatDate = value => {
  const data = parseISO(value);
  return isValid(data) ?format(data, 'dd/MM/yyyy') : '';
};

export const formatPercent = value => percentFormatter.format(value);

export const formatPhone = value => {
  if (!value) return '';
  const digits = `${value}`.replace(/\D/g, '');
  if (digits.length === 11) {
    return `(${digits.slice(0, 2)}) ${digits.slice(2, 7)}-${digits.slice(7)}`;
  }
  if (digits.length === 10) {
    return `(${digits.slice(0, 2)}) ${digits.slice(2, 6)}-${digits.slice(6)}`;
  }
  return value;
};

export const getInitials = name => {
  if (!name) return '';
  const parts = name.trim().split(/\s+/).filter(Boolean);
  return parts
    .slice(0, 2)
    .map(part => part[0])
    .join('')
    .toUpperCase();
};

export const getStatusVariant = status => {
  const normalized = normalizeSearchTerm(status);
  const variants = {
    disponivel: { label: 'Disponível', color: 'green' },
    disponível: { label: 'Disponível', color: 'green' },
    reserva: { label: 'Reserva', color: 'blue' },
    reservado: { label: 'Reservado', color: 'blue' },
    andamento: { label: 'Em andamento', color: 'orange' },
    'em andamento': { label: 'Em andamento', color: 'orange' },
    finalizado: { label: 'Finalizado', color: 'green' },
    cancelado: { label: 'Cancelado', color: 'red' },
    ativo: { label: 'Ativo', color: 'green' },
    inativo: { label: 'Inativo', color: 'gray' }
  };
  return variants[normalized] || { label: status || 'Sem status', color: 'gray' };
};

export const getCategoryVariant = category => {
  const normalized = normalizeSearchTerm(category);
  const variants = {
    formandas: { label: 'Formandas', color: 'purple' },
    mães: { label: 'Mães', color: 'orange' },
    maes: { label: 'Mães', color: 'orange' },
    madrinha: { label: 'Madrinha', color: 'purple' },
    aniversariante: { label: 'Aniversariante', color: 'green' },
    festa: { label: 'Festa', color: 'purple' },
    premium: { label: 'Premium', color: 'yellow' },
    casual: { label: 'Casual', color: 'pink' },
    luxo: { label: 'Luxo', color: 'pink' }
  };
  return variants[normalized] || { label: category || 'Sem categoria', color: 'gray' };
};

export const calculateAverageTicket = items => {
  if (!items || !items.length) return 0;
  return calculateTotalRevenue(items) / items.length;
};

export const calculateTotalRevenue = items =>
  (items || []).reduce(
    (total, item) =>
      total +
      Number(
        item.valor ||
          item.valor_aluguel ||
          item.valor_negociado ||
          item.valor_previsto_cliente ||
          item.total ||
          0
      ),
    0
  );

export const calculateActiveReservations = reservations =>
  (reservations || []).filter(item => ['RESERVA', 'ANDAMENTO', 'reservado', 'reserva'].includes(item.status)).length;

export const groupByMonth = records =>
  groupBy(records || [], record => {
    const date = parseISO(
      record.data ||
        record.data_retirada ||
        record.data_reserva ||
        record.data_evento ||
        record.created_at ||
        ''
    );
    return isValid(date) ?format(date, 'yyyy-MM') : 'sem-data';
  });

export const calculateBestMonth = monthlyData => {
  const values = Object.entries(monthlyData || {});
  if (!values.length) return null;
  return values.reduce(
    (best, [month, records]) => {
      const total = Array.isArray(records) ?records.length : Number(records || 0);
      return total > best.total ?{ month, total } : best;
    },
    { month: '', total: 0 }
  );
};

export const calculateAnnualGrowth = (current, previous) => {
  const currentValue = Number(current || 0);
  const previousValue = Number(previous || 0);
  if (!previousValue) return currentValue ?100 : 0;
  return Math.round(((currentValue - previousValue) / previousValue) * 100);
};

export const calculateVolumeDistribution = records => {
  const total = (records || []).length;
  return [
    { label: 'Baixo', min: 0, max: 4 },
    { label: 'Médio', min: 5, max: 14 },
    { label: 'Alto', min: 15, max: Infinity }
  ].map(range => {
    const active = total >= range.min && total <= range.max;
    return {
      ...range,
      total: active ?total : 0,
      percent: active ?100 : 0
    };
  });
};

export const normalizeDashboardStats = data => ({
  clientes: Number(data?.clientes || 0),
  itens: Number(data?.itens || 0),
  vendedoras: Number(data?.vendedoras || 0),
  alugueis: Number(data?.alugueis || 0)
});

export const buildMetricCards = data => [
  { key: 'clientes', title: 'Clientes totais', value: Number(data?.clientes || 0) },
  { key: 'itens', title: 'Itens totais', value: Number(data?.itens || 0) },
  { key: 'vendedoras', title: 'Vendedoras totais', value: Number(data?.vendedoras || 0) },
  { key: 'alugueis', title: 'Aluguéis no ano', value: Number(data?.alugueis || 0) }
];

export const buildActiveFilterChips = filters =>
  Object.entries(filters || {})
    .filter(([, value]) => value !== undefined && value !== null && value !== '' && value !== 1)
    .map(([key, value]) => ({ key, label: key, value }));

export const clearFilters = defaults => ({ ...(defaults || {}) });

export const normalizeSearchTerm = value =>
  `${value || ''}`
    .trim()
    .toLowerCase()
    .normalize('NFD')
    .replace(/[\u0300-\u036f]/g, '');

export const sortByRecentDate = records =>
  orderBy(records || [], [record => record.data || record.data_retirada || record.created_at], ['desc']);

export const calculateFormProgress = (values, requiredFields) => {
  if (!requiredFields || !requiredFields.length) return 0;
  const filled = requiredFields.filter(field => {
    const value = values && values[field];
    if (Array.isArray(value)) return value.length > 0;
    return value !== undefined && value !== null && value !== '';
  }).length;
  return Math.round((filled / requiredFields.length) * 100);
};
