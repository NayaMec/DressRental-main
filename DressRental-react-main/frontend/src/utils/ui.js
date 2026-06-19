import { isValid, parseISO, format } from 'date-fns';
import get from 'lodash/get';
import isNil from 'lodash/isNil';
import isString from 'lodash/isString';

const currencyFormatter = new Intl.NumberFormat('pt-BR', {
  style: 'currency',
  currency: 'BRL'
});

const percentFormatter = new Intl.NumberFormat('pt-BR', {
  style: 'percent',
  minimumSignificantDigits: 2
});

export const safeText = (value, fallback = 'Não informado') => {
  if (isNil(value)) return fallback;
  if (isString(value) && !value.trim()) return fallback;
  return value;
};

export const safeNumber = (value, fallback = 0) => {
  const number = Number(value);
  return Number.isFinite(number) ? number : fallback;
};

export const safeCurrency = value => safeNumber(value, 0);

export const safeDate = value => {
  if (!value) return null;
  const data = value instanceof Date ? value : parseISO(value);
  return isValid(data) ? data : null;
};

export const formatCurrency = value => currencyFormatter.format(safeCurrency(value));

export const formatDate = value => {
  const data = safeDate(value);
  return data ? format(data, 'dd/MM/yyyy') : 'Data não informada';
}

export const formatPercent = value => percentFormatter.format(value);

export const formatPhone = phone => safeText(phone, 'Telefone não informado');

export const getInitials = name => {
  const text = safeText(name, '').trim();
  if (!text) return '?';
  return text
    .split(/\s+/)
    .slice(0, 2)
    .map(part => part.charAt(0).toUpperCase())
    .join('');
};

export const getStatusVariant = status => {
  const variants = {
    RESERVA: 'blue',
    ANDAMENTO: 'orange',
    FINALIZADO: 'green',
    CANCELADO: 'red',
    AGENDADO: 'blue'
  };
  return variants[status] || 'gray';
};

export const getCategoryVariant = category => {
  const variants = {
    VESTIDO_LONGO: 'purple',
    VESTIDO_CURTO: 'pink',
    ACESSORIO: 'teal'
  };
  return variants[category] || 'gray';
};

export const shouldRenderAlert = message => {
  if (!message) return false;
  if (Array.isArray(message)) return message.some(Boolean);
  if (typeof message === 'object') return Object.keys(message).length > 0;
  return Boolean(String(message).trim());
};

export const validateContractData = data => {
  const missing = [];
  if (!safeText(get(data, 'nacionalidade'), '')) missing.push('nacionalidade');
  if (!safeText(get(data, 'estado_civil'), '')) missing.push('estado civil');
  if (!safeDate(get(data, 'data'))) missing.push('data do contrato');
  return {
    isValid: missing.length === 0,
    missing,
    message: missing.length
      ? `Não foi possível gerar o contrato. Verifique: ${missing.join(', ')}.`
      : ''
  };
};

export const buildContractPayload = data => {
  const estadoCivil = get(data, 'estado_civil.value', get(data, 'estado_civil'));
  const contractDate = safeDate(get(data, 'data'));
  return {
    nacionalidade: safeText(get(data, 'nacionalidade'), ''),
    estado_civil: estadoCivil || null,
    data: contractDate ? format(contractDate, 'yyyy-MM-dd') : null
  };
};

export const normalizeClientData = client => ({
  ...client,
  nome: safeText(get(client, 'nome'), 'Sem nome'),
  telefone: formatPhone(get(client, 'telefone')),
  celular: formatPhone(get(client, 'celular')),
  email: safeText(get(client, 'email'), 'E-mail não informado')
});

export const normalizeItemData = item => ({
  ...item,
  referencia: safeText(get(item, 'referencia')),
  valor_aluguel: safeCurrency(get(item, 'valor_aluguel')),
  valor_caucao: safeCurrency(get(item, 'valor_caucao'))
});

export const normalizeRentalData = rental => ({
  ...rental,
  cliente_nome: safeText(get(rental, 'cliente_nome'), 'Sem nome'),
  total_itens: safeCurrency(get(rental, 'total_itens')),
  total_pagamentos_cliente: safeCurrency(get(rental, 'total_pagamentos_cliente')),
  aluguel_itens: (get(rental, 'aluguel_itens') || []).map(normalizeItemData)
});
