import React from 'react';
import { Link as RouterLink, useNavigate } from 'react-router-dom';
import {
  AspectRatio,
  Badge,
  Box,
  Button,
  Flex,
  HStack,
  IconButton,
  Image,
  Input,
  SimpleGrid,
  Stack,
  Tab,
  TabList,
  Tabs,
  Text
} from '@chakra-ui/react';
import { FaHeart, FaPlus, FaSearch, FaSlidersH, FaTshirt } from 'react-icons/fa';
import { stringify } from 'qs';
import get from 'lodash/get';
import find from 'lodash/find';

import {
  useGetOptionsTiposItem,
  useGetOptionsTamanhosItem,
  useGetOptionsCoresItem,
  useGetOptionsValoresLimiteItem
} from 'actions/options';
import { useGetItens, useGetItensTotal } from 'actions/itens';
import {
  ColorPicker,
  EmptyState,
  FilterChip,
  LoadingSkeleton,
  PageHeader,
  Paginator,
  SectionCard,
  StatusBadge
} from 'components/ui';
import { Select, InputDate } from 'components/form';
import { useSearchParams, useDocumentTitle } from 'customHooks';
import { findItemColorOption, itemColorOptions } from 'utils/itemColors';
import { buildActiveFilterChips, clearFilters, formatCurrency, normalizeSearchTerm } from 'utils/ui';

const initialFiltros = {
  page: 1,
  tipo: '',
  tipo_grupo: '',
  tamanho: '',
  cor: '',
  valor_limite: '',
  data: '',
  search: ''
};

const getItemStatus = item => {
  if (!item.ativo) return 'Inativo';
  if (item.is_lavanderia) return 'Em andamento';
  if (item.is_alugado) return 'Reservado';
  return 'Disponível';
};

const getItemTypeLabel = item => {
  if (item.tipo_item === 'ACESSORIO') return 'Acessório';
  if (item.tipo_item === 'VESTIDO_CURTO') return 'Vestido curto';
  return 'Vestido longo';
};

const getFilterLabel = (key, value, lookups) => {
  const labels = {
    tipo_grupo: 'Categoria',
    tipo: 'Tipo',
    tamanho: 'Tamanho',
    cor: 'Cor',
    valor_limite: 'Preco',
    data: 'Data',
    search: 'Busca'
  };

  if (key === 'tipo_grupo') return { label: labels[key], value: value === 'VESTIDOS' ?'Vestidos' : value };
  if (key === 'tipo') return { label: labels[key], value: get(lookups.tipo[value], 'label', value) };
  if (key === 'tamanho') return { label: labels[key], value };
  if (key === 'cor') return { label: labels[key], value };
  if (key === 'valor_limite') return { label: labels[key], value: `ate ${formatCurrency(Number(value))}` };
  return { label: labels[key] || key, value };
};

const ItensTotal = () => {
  const { data } = useGetItensTotal();
  return (
    <HStack color="text.secondary" fontSize="sm" spacing={4}>
      <HStack>
        <Box boxSize={2} rounded="full" bg="brand.400" />
        <Text>DressRental: {data ?data.data.DressRental : '-'}</Text>
      </HStack>
      <HStack>
        <Box boxSize={2} rounded="full" bg="purple.400" />
        <Text>Anunciantes: {data ?data.data.anunciantes : '-'}</Text>
      </HStack>
    </HStack>
  );
};

const Filtros = ({ value, onChange, onClear }) => {
  const { data: tipos, status: statusTipos } = useGetOptionsTiposItem();
  const { data: tamanhos, status: statusTamanho } = useGetOptionsTamanhosItem();
  const { status: statusCores } = useGetOptionsCoresItem();
  const { data: valoresLimite, status: statusValoresLimite } = useGetOptionsValoresLimiteItem();
  const [termoPesquisa, setTermoPesquisa] = React.useState(value.search || '');

  React.useEffect(() => {
    setTermoPesquisa(value.search || '');
  }, [value.search]);

  const isLoadingTipos = statusTipos === 'loading';
  const isLoadingTamanhos = statusTamanho === 'loading';
  const isLoadingCores = statusCores === 'loading';
  const isLoadingValoresLimite = statusValoresLimite === 'loading';

  return (
    <SectionCard>
      <SimpleGrid columns={[1, 1, 2, 4]} spacing={4}>
        <Flex
          as="form"
          noValidate
          onSubmit={event => {
            event.preventDefault();
            onChange({ search: normalizeSearchTerm(termoPesquisa) ?termoPesquisa : '', page: 1 });
          }}
        >
          <Input
            placeholder="Buscar itens..."
            roundedRight={0}
            value={termoPesquisa}
            onChange={event => setTermoPesquisa(event.target.value)}
          />
          <IconButton aria-label="Buscar itens" type="submit" roundedLeft={0} icon={<FaSearch />} />
        </Flex>
        <Select
          value={!isLoadingTipos && find(tipos.data, tipo => tipo.value === value.tipo)}
          isLoading={isLoadingTipos}
          options={!isLoadingTipos && tipos.data}
          onChange={tipo => onChange({ tipo: tipo ?tipo.value : '', tipo_grupo: '', page: 1 })}
          isClearable
        />
        <Select
          value={!isLoadingTamanhos && find(tamanhos.data, tamanho => tamanho.value === value.tamanho)}
          isLoading={isLoadingTamanhos}
          options={!isLoadingTamanhos && tamanhos.data}
          onChange={tamanho => onChange({ tamanho: tamanho ?tamanho.value : '', page: 1 })}
          isClearable
        />
        <Select
          value={
            !isLoadingValoresLimite &&
            find(valoresLimite.data, valorLimite => valorLimite.value === value.valor_limite)
          }
          isLoading={isLoadingValoresLimite}
          options={!isLoadingValoresLimite && valoresLimite.data}
          onChange={valorLimite => onChange({ valor_limite: valorLimite ?valorLimite.value : '', page: 1 })}
          isClearable
        />
      </SimpleGrid>
      <SimpleGrid columns={[1, 1, 2]} spacing={4} alignItems="end">
        <Stack spacing={2}>
          <Text color="text.secondary" fontSize="sm" fontWeight="600">
            Data disponível
          </Text>
          <InputDate
            value={value.data}
            onChange={data => onChange({ data: data || '', page: 1 })}
          />
        </Stack>
        <Stack spacing={2}>
          <Text color="text.secondary" fontSize="sm" fontWeight="600">
            Totais ativos
          </Text>
          <ItensTotal />
        </Stack>
      </SimpleGrid>
      <Stack spacing={3}>
        <Text color="text.secondary" fontSize="sm" fontWeight="600">
          Cor
        </Text>
        {isLoadingCores ?(
          <LoadingSkeleton rows={1} />
        ) : (
          <ColorPicker
            options={itemColorOptions}
            value={value.cor}
            onChange={cor => onChange({ cor, page: 1 })}
          />
        )}
      </Stack>
      <HStack justify="space-between" wrap="wrap">
        <Button leftIcon={<FaSlidersH />} variant="outline" onClick={onClear}>
          Limpar filtro
        </Button>
      </HStack>
    </SectionCard>
  );
};

const ItemCard = ({ item }) => {
  const colorOption = findItemColorOption(item.cor);

  return (
    <Stack
      as={RouterLink}
      to={`/itens/${item.id}`}
      bg="surface.card"
      border="1px solid"
      borderColor="gray.200"
      borderRadius="lg"
      boxShadow="card"
      overflow="hidden"
      spacing={0}
      _hover={{ transform: 'translateY(-2px)', boxShadow: 'lg', borderColor: 'brand.200' }}
      transition="all 0.2s ease"
    >
      <AspectRatio ratio={4 / 3} bg="surface.muted">
        <Box position="relative">
          <Image src={item.url_thumbnail} alt={item.referencia} objectFit="cover" w="100%" h="100%" fallbackSrc="/static/img/item/default.png" />
          <IconButton
            aria-label="Favoritar item"
            icon={<FaHeart />}
            size="sm"
            variant="ghost"
            color="white"
            position="absolute"
            right={2}
            top={2}
            onClick={event => event.preventDefault()}
          />
        </Box>
      </AspectRatio>
      <Stack spacing={2} p={3}>
        <Flex justify="space-between" align="start" gap={2}>
          <Stack spacing={0}>
            <Text fontWeight="700" color="text.primary" noOfLines={1}>
              {item.referencia || 'Item sem referência'}
            </Text>
            <Text color="text.secondary" fontSize="sm">
              Tamanho {item.tamanho || '-'}
            </Text>
          </Stack>
          <StatusBadge status={getItemStatus(item)} />
        </Flex>
        <Text color="text.secondary" fontSize="sm" noOfLines={2}>
          {item.descricao || item.marca || getItemTypeLabel(item)}
        </Text>
        <Flex align="center" justify="space-between" gap={2}>
          <HStack spacing={2}>
            {colorOption && <Box boxSize={3} rounded="full" bg={colorOption.color} border="1px solid" borderColor={colorOption.borderColor || 'gray.300'} />}
            <Text color="text.secondary" fontSize="xs">
              {item.cor || 'Sem cor'}
            </Text>
          </HStack>
          {item.valor_aluguel && (
            <Text color="text.primary" fontSize="sm" fontWeight="700">
              {formatCurrency(item.valor_aluguel)}
            </Text>
          )}
        </Flex>
      </Stack>
    </Stack>
  );
};

const ItensGrid = ({ filtros, onPaginate }) => {
  const { page, tipo_grupo } = filtros;
  const apiFiltros = React.useMemo(() => {
    const { tipo_grupo: _tipoGrupo, ...rest } = filtros;
    return rest;
  }, [filtros]);
  const { status, data: itens, error, hasNext, isFetching } = useGetItens(apiFiltros);

  if (status === 'loading') {
    return (
      <SimpleGrid columns={[1, 2, 3, 4]} spacing={5}>
        {Array.from({ length: 8 }).map((_, index) => (
          <LoadingSkeleton key={index} rows={3} />
        ))}
      </SimpleGrid>
    );
  }

  if (status === 'error') {
    return <EmptyState title="Não foi possível carregar os itens" description={get(error, 'response.data.detail')} />;
  }

  const results = itens.data.results.filter(item => {
    if (tipo_grupo === 'VESTIDOS') return item.tipo_item !== 'ACESSORIO';
    return true;
  });

  if (results.length === 0) {
    return (
      <EmptyState
        icon={FaTshirt}
        title="Nenhum item encontrado"
        description="Ajuste os filtros ou cadastre um novo vestido ou acessório."
      />
    );
  }

  return (
    <Stack spacing={5}>
      <Text color="text.secondary" fontSize="sm">
        {itens.data.count || results.length} resultados encontrados
      </Text>
      <SimpleGrid columns={[1, 2, 3, 4, 5]} spacing={5}>
        {results.map(item => (
          <ItemCard key={item.id} item={item} />
        ))}
      </SimpleGrid>
      <Paginator page={page} onPaginate={onPaginate} hasNext={hasNext} isFetching={isFetching} />
    </Stack>
  );
};

const Lista = () => {
  const searchParams = useSearchParams(initialFiltros);
  useDocumentTitle('Itens');

  const [filtros, setFiltrosState] = React.useState(searchParams);
  const history = useNavigate();

  const setFiltros = React.useCallback(
    newFiltros => {
      const mergedFilters = { ...searchParams, ...newFiltros };
      history(`?${stringify(mergedFilters)}`, { replace: true });
    },
    [history, searchParams]
  );

  React.useEffect(() => {
    setFiltrosState(searchParams);
  }, [searchParams]);

  const lookups = React.useMemo(() => ({ tipo: {} }), []);
  const activeChips = buildActiveFilterChips(filtros).filter(chip => chip.key !== 'page');
  const tabIndex = filtros.tipo === 'ACESSORIO' ?2 : filtros.tipo_grupo === 'VESTIDOS' ?1 : 0;

  return (
    <Stack spacing={6} p={6}>
      <PageHeader
        title="Itens"
        description={activeChips.length ?'Resultados filtrados para sua busca.' : 'Visualize vestidos e acessórios disponíveis para aluguel.'}
        secondaryActions={
          <Button variant="outline" leftIcon={<FaSlidersH />} onClick={() => setFiltros(clearFilters(initialFiltros))}>
            Limpar filtro
          </Button>
        }
        primaryAction={
          <Button as={RouterLink} to="form" leftIcon={<FaPlus />}>
            Adicionar item
          </Button>
        }
      />
      <Filtros
        value={filtros}
        onChange={newFiltros => setFiltros({ ...newFiltros, page: 1 })}
        onClear={() => setFiltros(clearFilters(initialFiltros))}
      />
      {activeChips.length > 0 && (
        <HStack wrap="wrap" spacing={2}>
          {activeChips.map(chip => {
            const display = getFilterLabel(chip.key, chip.value, lookups);
            return (
              <FilterChip
                key={chip.key}
                label={display.label}
                value={display.value}
                onRemove={() => setFiltros({ [chip.key]: '', page: 1 })}
              />
            );
          })}
        </HStack>
      )}
      <Tabs variant="soft-rounded" colorScheme="red" index={tabIndex} onChange={index => {
        if (index === 0) setFiltros({ tipo: '', tipo_grupo: '', page: 1 });
        if (index === 1) setFiltros({ tipo: '', tipo_grupo: 'VESTIDOS', page: 1 });
        if (index === 2) setFiltros({ tipo: 'ACESSORIO', tipo_grupo: '', page: 1 });
      }}>
        <TabList gap={3}>
          <Tab>Todos</Tab>
          <Tab>Vestidos</Tab>
          <Tab>Acessórios</Tab>
        </TabList>
      </Tabs>
      <ItensGrid filtros={filtros} onPaginate={page => setFiltros({ page })} />
    </Stack>
  );
};

export default Lista;
