import React from 'react';
import { Link as RouterLink } from 'react-router-dom';
import {
  Badge,
  Box,
  Button,
  Divider,
  Flex,
  HStack,
  IconButton,
  SimpleGrid,
  Stack,
  Text
} from '@chakra-ui/react';
import {
  FaBoxOpen,
  FaCalendarAlt,
  FaChartLine,
  FaDownload,
  FaFileAlt,
  FaPlus,
  FaTshirt,
  FaUsers,
  FaUserTie,
  FaEllipsisV
} from 'react-icons/fa';
import join from 'lodash/join';
import map from 'lodash/map';

import { useGetAlugueis, useGetAlugueisDevolucoes, useGetAlugueisRetiradas } from 'actions/alugueis';
import { useGetClientes } from 'actions/clientes';
import { useGetConfiguracoes, useDownloadRelatorio } from 'actions/configuracoes';
import { useGetItens, useGetItensTotal } from 'actions/itens';
import { useGetLavanderiasIndo, useGetLavanderiasVoltando } from 'actions/lavanderias';
import { useGetMe } from 'actions/me';
import { useGetVendedoras } from 'actions/vendedoras';
import {
  AvatarInitials,
  EmptyState,
  LoadingSkeleton,
  MetricCard,
  SectionCard,
  StatusAluguel,
  StatusLavanderia
} from 'components/ui';
import { useDocumentTitle } from 'customHooks';
import {
  calculateAnnualGrowth,
  calculateAverageTicket,
  calculateBestMonth,
  calculateVolumeDistribution,
  formatCurrency,
  formatDate,
  formatPercent,
  groupByMonth
} from 'utils/ui';

const periodOptions = [
  { value: 12, label: '12 meses' },
  { value: 6, label: '6 meses' },
  { value: 1, label: 'Mês' }
];

const StoreCard = ({ me, configuracoes, onExport, isExporting }) => (
  <SectionCard>
    <Flex direction={['column', 'row']} justify="space-between" gap={5}>
      <HStack align="start" spacing={4}>
        <AvatarInitials name="DressRental" size="lg" />
        <Stack spacing={2}>
          <HStack wrap="wrap">
            <Text color="text.primary" fontSize="2xl" fontWeight="800">
              DressRental
            </Text>
            <Badge colorScheme="red">Plano profissional</Badge>
          </HStack>
          <Text color="text.secondary">Gestão para aluguel de vestidos e acessórios</Text>
          <HStack color="text.secondary" fontSize="sm" wrap="wrap" spacing={4}>
            <Text>Tipo: Loja / anunciante</Text>
            <Text>Localização: Brasil</Text>
            <Text>Criação: {formatDate(new Date().toISOString()) || 'Data não informada'}</Text>
            <Text>Responsável: {me?.nome || 'Sem responsável'}</Text>
          </HStack>
          {configuracoes && (
            <HStack wrap="wrap">
              <Badge colorScheme="green">Reserva {formatPercent(configuracoes.percentual_reserva)}</Badge>
              <Badge colorScheme="purple">Anunciante {formatPercent(configuracoes.percentual_anunciante)}</Badge>
              <Badge colorScheme="orange">Vendedora {formatPercent(configuracoes.percentual_vendedora)}</Badge>
            </HStack>
          )}
        </Stack>
      </HStack>
      <HStack alignSelf={['stretch', 'start']}>
        <Button as={RouterLink} to="/configuracoes/form" variant="outline">
          Editar
        </Button>
        <Button leftIcon={<FaDownload />} onClick={onExport} isLoading={isExporting}>
          Exportar
        </Button>
        <IconButton aria-label="Mais ações" variant="outline" icon={<FaEllipsisV />} />
      </HStack>
    </Flex>
  </SectionCard>
);

const PerformanceChart = ({ records, period, onPeriodChange, isLoading }) => {
  const monthly = groupByMonth(records);
  const months = Object.entries(monthly)
    .filter(([month]) => month !== 'sem-data')
    .slice(-period);
  const max = Math.max(...months.map(([, values]) => values.length), 1);

  return (
    <SectionCard title="Desempenho" description="Aluguéis por mês" icon={FaChartLine}>
      <HStack justify="flex-end" wrap="wrap">
        {periodOptions.map(option => (
          <Button
            key={option.value}
            size="sm"
            variant={period === option.value ?'solid' : 'outline'}
            onClick={() => onPeriodChange(option.value)}
          >
            {option.label}
          </Button>
        ))}
      </HStack>
      {isLoading ?(
        <LoadingSkeleton rows={4} />
      ) : months.length ?(
        <HStack align="end" spacing={3} minH="220px" overflowX="auto" pt={4}>
          {months.map(([month, values]) => (
            <Stack key={month} align="center" justify="end" minW="64px" h="220px">
              <Text fontSize="xs" color="text.secondary">{values.length}</Text>
              <Box
                w="36px"
                h={`${Math.max((values.length / max) * 170, 16)}px`}
                rounded="full"
                bg="brand.400"
                boxShadow="0 12px 24px rgba(233, 95, 106, 0.24)"
              />
              <Text fontSize="xs" color="text.secondary">
                {month.slice(5)}
              </Text>
            </Stack>
          ))}
        </HStack>
      ) : (
        <EmptyState icon={FaChartLine} title="Sem dados no período" description="Os aluguéis aparecerão aqui conforme forem registrados." />
      )}
    </SectionCard>
  );
};

const Highlights = ({ records }) => {
  const monthly = groupByMonth(records);
  const bestMonth = calculateBestMonth(monthly);
  const monthlyCount = Object.values(monthly).filter(Array.isArray).length;
  const average = monthlyCount ?Math.round(records.length / monthlyCount) : 0;
  const current = records.filter(record => `${record.data_retirada || record.data_reserva || ''}`.startsWith(`${new Date().getFullYear()}`)).length;
  const previous = records.filter(record => `${record.data_retirada || record.data_reserva || ''}`.startsWith(`${new Date().getFullYear() - 1}`)).length;

  return (
    <SectionCard title="Destaques do período">
      <SimpleGrid columns={[1, 1, 3]} spacing={4}>
        <MetricCard icon={FaCalendarAlt} title="Melhor mês" value={bestMonth?.month || '-'} description={bestMonth ?`${bestMonth.total} aluguéis` : 'Sem histórico'} />
        <MetricCard icon={FaChartLine} title="Média mensal" value={average} description="Aluguéis por mês" />
        <MetricCard icon={FaChartLine} title="Crescimento anual" value={`${calculateAnnualGrowth(current, previous)}%`} description="Comparado ao ano anterior" />
      </SimpleGrid>
    </SectionCard>
  );
};

const Distribution = ({ records }) => {
  const distribution = calculateVolumeDistribution(records);

  return (
    <SectionCard title="Distribuição dos aluguéis" description="Faixa de volume no período">
      <Stack spacing={4}>
        {distribution.map(item => (
          <Stack key={item.label} spacing={1}>
            <HStack justify="space-between">
              <Text fontWeight="700">{item.label}</Text>
              <Text color="text.secondary" fontSize="sm">{item.total} registros</Text>
            </HStack>
            <Box h="10px" bg="gray.100" rounded="full" overflow="hidden">
              <Box h="100%" w={`${item.percent}%`} bg={item.percent ?'brand.400' : 'gray.200'} />
            </Box>
          </Stack>
        ))}
      </Stack>
    </SectionCard>
  );
};

const ActivityRow = ({ icon, title, description, status, to }) => (
  <HStack as={RouterLink} to={to} spacing={3} p={3} rounded="lg" _hover={{ bg: 'brand.50' }}>
    <Flex align="center" justify="center" boxSize={9} rounded="full" bg="brand.50" color="brand.500">
      <Box as={icon} />
    </Flex>
    <Stack spacing={0} flex="1">
      <Text fontWeight="700">{title}</Text>
      <Text color="text.secondary" fontSize="sm" noOfLines={1}>{description}</Text>
    </Stack>
    {status}
  </HStack>
);

const RecentActivities = ({ retiradas, devolucoes, lavanderiasIndo, lavanderiasVoltando, isLoading }) => {
  if (isLoading) return <LoadingSkeleton rows={5} />;

  const activities = [
    ...(retiradas || []).slice(0, 2).map(item => ({
      id: `retirada-${item.id}`,
      icon: FaCalendarAlt,
      title: 'Aluguel para retirada',
      description: `${item.cliente_nome} - ${join(map(item.itens, 'referencia'), ', ')}`,
      to: `/aluguel/${item.id}`,
      status: <StatusAluguel value={item.status} />
    })),
    ...(devolucoes || []).slice(0, 2).map(item => ({
      id: `devolucao-${item.id}`,
      icon: FaCalendarAlt,
      title: 'Devolucao prevista',
      description: `${item.cliente_nome} - ${join(map(item.itens, 'referencia'), ', ')}`,
      to: `/aluguel/${item.id}`,
      status: <StatusAluguel value={item.status} />
    })),
    ...(lavanderiasIndo || []).slice(0, 1).map(item => ({
      id: `lavanderia-ida-${item.id}`,
      icon: FaBoxOpen,
      title: 'Item indo para lavanderia',
      description: item.item_referencia,
      to: `/lavanderia/${item.id}`,
      status: <StatusLavanderia value={item.status} />
    })),
    ...(lavanderiasVoltando || []).slice(0, 1).map(item => ({
      id: `lavanderia-volta-${item.id}`,
      icon: FaBoxOpen,
      title: 'Item voltando da lavanderia',
      description: item.item_referencia,
      to: `/lavanderia/${item.id}`,
      status: <StatusLavanderia value={item.status} />
    }))
  ];

  return (
    <SectionCard title="Atividades recentes">
      {activities.length ?(
        <Stack divider={<Divider />}>
          {activities.map(activity => <ActivityRow key={activity.id} {...activity} />)}
        </Stack>
      ) : (
        <EmptyState icon={FaCalendarAlt} title="Sem atividades recentes" description="As movimentações importantes da loja aparecem aqui." />
      )}
    </SectionCard>
  );
};

const QuickAccess = () => (
  <SectionCard title="Acesso rápido">
    <SimpleGrid columns={[1, 2, 4]} spacing={3}>
      <Button as={RouterLink} to="/aluguel/form" leftIcon={<FaPlus />}>Novo aluguel</Button>
      <Button as={RouterLink} to="/clientes/form" leftIcon={<FaPlus />} variant="outline">Novo cliente</Button>
      <Button as={RouterLink} to="/itens/form" leftIcon={<FaPlus />} variant="outline">Novo item</Button>
      <Button as={RouterLink} to="/configuracoes" leftIcon={<FaFileAlt />} variant="outline">Relatórios</Button>
    </SimpleGrid>
  </SectionCard>
);

const Inicio = () => {
  const [period, setPeriod] = React.useState(12);
  const { data: me } = useGetMe();
  const { data: configuracoes } = useGetConfiguracoes();
  const { data: clientes, status: statusClientes } = useGetClientes({ page: 1 });
  const { data: itens, status: statusItens } = useGetItens({ page: 1 });
  const { data: itensTotal } = useGetItensTotal();
  const { data: vendedoras, status: statusVendedoras } = useGetVendedoras({ page: 1 });
  const { data: alugueis, status: statusAlugueis } = useGetAlugueis({ page: 1 });
  const { data: retiradas, status: statusRetiradas } = useGetAlugueisRetiradas({ page: 1 });
  const { data: devolucoes, status: statusDevolucoes } = useGetAlugueisDevolucoes({ page: 1 });
  const { data: lavanderiasIndo, status: statusLavanderiasIndo } = useGetLavanderiasIndo({ page: 1 });
  const { data: lavanderiasVoltando, status: statusLavanderiasVoltando } = useGetLavanderiasVoltando({ page: 1 });
  const [baixarRelatorio, { isFetching: isExporting }] = useDownloadRelatorio();
  useDocumentTitle('Resumo da loja');

  const aluguelRecords = alugueis?.data?.results || [];
  const totalItens = itensTotal?.data
    ?Number(itensTotal.data.DressRental || 0) + Number(itensTotal.data.anunciantes || 0)
    : itens?.data?.count || 0;
  const isLoadingActivities =
    statusRetiradas === 'loading' ||
    statusDevolucoes === 'loading' ||
    statusLavanderiasIndo === 'loading' ||
    statusLavanderiasVoltando === 'loading';

  return (
    <Stack spacing={6} py={6} minW={0}>
        <StoreCard
          me={me?.data}
          configuracoes={configuracoes?.data}
          onExport={() => baixarRelatorio()}
          isExporting={isExporting}
        />
        <SimpleGrid columns={[1, 2, 4]} spacing={4}>
          <MetricCard icon={FaUsers} title="Clientes totais" value={statusClientes === 'loading' ?'-' : clientes?.data?.count || 0} description="Base cadastrada" />
          <MetricCard icon={FaTshirt} title="Itens totais" value={statusItens === 'loading' ?'-' : totalItens} description="Vestidos e acessórios" />
          <MetricCard icon={FaUserTie} title="Vendedoras totais" value={statusVendedoras === 'loading' ?'-' : vendedoras?.data?.count || 0} description="Equipe ativa" />
          <MetricCard icon={FaCalendarAlt} title="Aluguéis no ano" value={statusAlugueis === 'loading' ?'-' : alugueis?.data?.count || 0} description={`Ticket médio ${formatCurrency(calculateAverageTicket(aluguelRecords))}`} />
        </SimpleGrid>
        <SimpleGrid columns={[1, 1, 2]} spacing={5} alignItems="stretch">
          <PerformanceChart records={aluguelRecords} period={period} onPeriodChange={setPeriod} isLoading={statusAlugueis === 'loading'} />
          <Stack spacing={5}>
            <Highlights records={aluguelRecords} />
            <Distribution records={aluguelRecords} />
          </Stack>
        </SimpleGrid>
        <QuickAccess />
        <RecentActivities
          retiradas={retiradas?.data?.results}
          devolucoes={devolucoes?.data?.results}
          lavanderiasIndo={lavanderiasIndo?.data?.results}
          lavanderiasVoltando={lavanderiasVoltando?.data?.results}
          isLoading={isLoadingActivities}
        />
    </Stack>
  );
};

export default Inicio;
