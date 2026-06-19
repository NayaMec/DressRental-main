/* eslint-env jest */

import {
  buildContractPayload,
  formatCurrency,
  formatDate,
  formatPhone,
  getInitials,
  normalizeClientData,
  normalizeItemData,
  normalizeRentalData,
  safeNumber,
  safeText,
  shouldRenderAlert,
  validateContractData
} from './ui';

describe('ui safety helpers', () => {
  test('formats empty or invalid values with safe fallbacks', () => {
    expect(safeText('')).toBe('Não informado');
    expect(safeText(null, 'Sem nome')).toBe('Sem nome');
    expect(safeNumber('abc', 10)).toBe(10);
    expect(formatCurrency(undefined)).toBe('R$ 0,00');
    expect(formatCurrency(Number.NaN)).toBe('R$ 0,00');
    expect(formatDate('invalid-date')).toBe('Data não informada');
    expect(formatDate('2026-06-19')).toBe('19/06/2026');
    expect(formatPhone('')).toBe('Telefone não informado');
    expect(getInitials('Maria Silva')).toBe('MS');
    expect(getInitials('')).toBe('?');
  });

  test('renders alerts only when there is visible content', () => {
    expect(shouldRenderAlert('')).toBe(false);
    expect(shouldRenderAlert([])).toBe(false);
    expect(shouldRenderAlert({})).toBe(false);
    expect(shouldRenderAlert(['Erro'])).toBe(true);
    expect(shouldRenderAlert({ detail: 'Erro' })).toBe(true);
  });

  test('validates and builds contract payloads', () => {
    const validData = {
      nacionalidade: 'brasileira',
      estado_civil: { value: 'solteira', label: 'Solteira' },
      data: '2026-06-19'
    };

    expect(validateContractData(validData)).toEqual({
      isValid: true,
      missing: [],
      message: ''
    });
    expect(buildContractPayload(validData)).toEqual({
      nacionalidade: 'brasileira',
      estado_civil: 'solteira',
      data: '2026-06-19'
    });

    const invalid = validateContractData({
      nacionalidade: '',
      estado_civil: null,
      data: 'invalid-date'
    });
    expect(invalid.isValid).toBe(false);
    expect(invalid.missing).toEqual([
      'nacionalidade',
      'estado civil',
      'data do contrato'
    ]);
    expect(invalid.message).toContain('Não foi possível gerar o contrato');
  });

  test('normalizes client, item and rental data', () => {
    expect(normalizeClientData({})).toMatchObject({
      nome: 'Sem nome',
      telefone: 'Telefone não informado',
      celular: 'Telefone não informado',
      email: 'E-mail não informado'
    });
    expect(normalizeItemData({ valor_aluguel: undefined })).toMatchObject({
      referencia: 'Não informado',
      valor_aluguel: 0,
      valor_caucao: 0
    });
    expect(normalizeRentalData({ aluguel_itens: [{ valor_caucao: 'abc' }] })).toMatchObject({
      cliente_nome: 'Sem nome',
      total_itens: 0,
      total_pagamentos_cliente: 0,
      aluguel_itens: [{ valor_caucao: 0 }]
    });
  });
});
