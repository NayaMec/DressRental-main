import React from 'react';
import { Link as RouterLink, useNavigate } from 'react-router-dom';
import { Button, ButtonGroup, Flex, Stack, Text } from '@chakra-ui/react';
import get from 'lodash/get';
import { FaEnvelope, FaPlus, FaRegCalendarCheck, FaRegUser, FaUsers } from 'react-icons/fa';
import { stringify } from 'qs';

import { useGetClientes } from 'actions/clientes';
import {
  ActionMenu,
  AvatarInitials,
  CategoryBadge,
  DataTable,
  EmptyState,
  FilterBar,
  MetricCard,
  PageHeader,
  Paginator,
  StatusBadge
} from 'components/ui';
import { useSearchParams, useDocumentTitle } from 'customHooks';
import {
  buildActiveFilterChips,
  clearFilters,
  formatDate,
  formatPhone
} from 'utils/ui';

const initialFiltros = {
  page: 1,
  categoria: '',
  status_cliente: ''
};

const categories = ['Todas', 'Formandas', 'Mães', 'Madrinha', 'Aniversariante'];
const statuses = ['Todos', 'Ativo', 'Inativo'];

const getClienteCategory = cliente => {
  if (cliente.categoria) return cliente.categoria;
  if (cliente.cores && cliente.cores.length) return cliente.cores[0];
  return 'Cliente';
};

const getClienteStatus = cliente => (cliente.ativo === false ?'Inativo' : 'Ativo');

const filterCurrentPage = (clientes, filtros) =>
  clientes.filter(cliente => {
    if (filtros.categoria && getClienteCategory(cliente) !== filtros.categoria) {
      return false;
    }
    if (filtros.status_cliente && getClienteStatus(cliente) !== filtros.status_cliente) {
      return false;
    }
    return true;
  });

const ClienteName = ({ cliente }) => (
  <Flex align="center" gap={3}>
    <AvatarInitials name={cliente.nome} src={cliente.foto_url} size="sm" />
    <Stack spacing={0}>
      <Text fontWeight="700">{cliente.nome}</Text>
      <Text color="text.secondary" fontSize="xs">
        #{cliente.id}
      </Text>
    </Stack>
  </Flex>
);

const ClienteContato = ({ cliente }) => (
  <Stack spacing={0}>
    <Text>{formatPhone(cliente.celular || cliente.telefone) || '-'}</Text>
    <Flex align="center" color="text.secondary" fontSize="xs" gap={1}>
      <FaEnvelope />
      <Text>{cliente.email || '-'}</Text>
    </Flex>
  </Stack>
);

const ClientesTable = ({ filtros, onPaginate }) => {
  const history = useNavigate();
  const { page } = filtros;
  const { status, data: clientes, error, hasNext, isFetching } = useGetClientes(filtros);

  if (status === 'error') {
    return (
      <EmptyState
        title="Não foi possível carregar clientes"
        description={get(error, 'response.data.detail') || 'Verifique a conexão com o backend.'}
      />
    );
  }

  const results = clientes ?filterCurrentPage(clientes.data.results, filtros) : [];

  const columns = [
    { key: 'numero', header: '#', render: cliente => String(cliente.id).padStart(2, '0') },
    { key: 'cliente', header: 'Cliente', render: cliente => <ClienteName cliente={cliente} /> },
    { key: 'contato', header: 'Contato', render: cliente => <ClienteContato cliente={cliente} /> },
    {
      key: 'categoria',
      header: 'Categoria',
      render: cliente => <CategoryBadge category={getClienteCategory(cliente)} />
    },
    { key: 'ultimo_aluguel', header: 'Último aluguel', render: () => '-' },
    {
      key: 'status',
      header: 'Status',
      render: cliente => <StatusBadge status={getClienteStatus(cliente)} />
    },
    {
      key: 'data',
      header: 'Data',
      render: cliente => formatDate(cliente.data_nascimento) || '-'
    }
  ];

  return (
    <Stack spacing={4}>
      <DataTable
        columns={columns}
        data={results}
        isLoading={status === 'loading'}
        onRowClick={cliente => history(`/clientes/${cliente.id}`)}
        emptyState={{
          icon: FaUsers,
          title: 'Nenhum cliente encontrado',
          description: 'Ajuste os filtros ou cadastre um novo cliente.'
        }}
        rowActions={cliente => (
          <ActionMenu
            actions={[
              { label: 'Ver detalhes', onClick: () => history(`/clientes/${cliente.id}`) },
              { label: 'Editar', onClick: () => history(`/clientes/${cliente.id}/form`) }
            ]}
          />
        )}
      />
      <Paginator page={page} onPaginate={onPaginate} isFetching={isFetching} hasNext={hasNext} />
    </Stack>
  );
};

const Lista = () => {
  const searchParams = useSearchParams(initialFiltros);
  const [filtros, setFiltrosState] = React.useState(searchParams);
  const [termoPesquisa, setTermoPesquisa] = React.useState('');
  const history = useNavigate();
  const { data: clientes } = useGetClientes(filtros);
  useDocumentTitle('Clientes');

  const setFiltros = React.useCallback(
    newFiltros => {
      const filtros = { ...searchParams, ...newFiltros };
      history(`?${stringify(filtros)}`, { replace: true });
    },
    [history, searchParams]
  );

  React.useEffect(() => {
    setTermoPesquisa(filtros.search || '');
  }, [filtros]);

  React.useEffect(() => {
    setFiltrosState(searchParams);
  }, [searchParams]);

  const totalClientes = clientes?.data?.count || clientes?.data?.results?.length || 0;
  const novosEsteMes = 0;

  const activeChips = buildActiveFilterChips(filtros)
    .filter(chip => !['page'].includes(chip.key))
    .map(chip => ({
      ...chip,
      label: chip.key === 'status_cliente' ?'Status' : chip.key,
      onRemove: () => setFiltros({ [chip.key]: '', page: 1 })
    }));

  return (
    <Stack spacing={6} p={6}>
      <PageHeader
        title="Clientes"
        description="Gerencie clientes, histórico e reservas em um só lugar."
        primaryAction={
          <Button as={RouterLink} to="form" colorScheme="blue" leftIcon={<FaPlus />}>
            Adicionar cliente
          </Button>
        }
      />

      <Flex gap={4} direction={['column', 'column', 'row']}>
        <MetricCard icon={FaUsers} title="Total de clientes" value={totalClientes} description="Clientes cadastrados" flex="1" />
        <MetricCard icon={FaRegCalendarCheck} title="Com reserva ativa" value="-" description="Disponível ao conectar dados" flex="1" />
        <MetricCard icon={FaRegUser} title="Novos este mês" value={novosEsteMes} description="Novos cadastros" flex="1" />
      </Flex>

      <FilterBar
        search={termoPesquisa}
        searchPlaceholder="Buscar por nome, telefone ou e-mail..."
        onSearchChange={setTermoPesquisa}
        onSearchSubmit={event => {
          event.preventDefault();
          setFiltros({ search: termoPesquisa, page: 1 });
        }}
        onClear={() => setFiltros(clearFilters(initialFiltros))}
        activeChips={activeChips}
        filters={
          <>
            <ButtonGroup size="sm" isAttached={false} flexWrap="wrap">
              {categories.map(category => (
                <Button
                  key={category}
                  variant={(category === 'Todas' && !filtros.categoria) || filtros.categoria === category ?'solid' : 'outline'}
                  colorScheme="blue"
                  onClick={() => setFiltros({ categoria: category === 'Todas' ?'' : category, page: 1 })}
                >
                  {category}
                </Button>
              ))}
            </ButtonGroup>
            <ButtonGroup size="sm">
              {statuses.map(status => (
                <Button
                  key={status}
                  variant={(status === 'Todos' && !filtros.status_cliente) || filtros.status_cliente === status ?'solid' : 'outline'}
                  colorScheme="blue"
                  onClick={() => setFiltros({ status_cliente: status === 'Todos' ?'' : status, page: 1 })}
                >
                  {status}
                </Button>
              ))}
            </ButtonGroup>
          </>
        }
      />

      <ClientesTable filtros={filtros} onPaginate={page => setFiltros({ page })} />
    </Stack>
  );
};

export default Lista;
