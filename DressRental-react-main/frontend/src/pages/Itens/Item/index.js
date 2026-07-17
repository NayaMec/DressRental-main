import React from 'react';
import { Link as RouterLink, useNavigate, useParams } from 'react-router-dom';
import {
  Alert,
  AlertIcon,
  Box,
  Button,
  Divider,
  Grid,
  HStack,
  SimpleGrid,
  Stack,
  Text
} from '@chakra-ui/react';
import { FaCalendarAlt, FaDollarSign, FaEdit, FaInfoCircle, FaPlus, FaTag, FaTshirt } from 'react-icons/fa';

import { useGetItem, useGetItensReservas } from 'actions/itens';
import {
  CategoryBadge,
  DisplayText,
  ImageGallery,
  LoadingSkeleton,
  MetricCard,
  PageHeader,
  SectionCard,
  StatusBadge
} from 'components/ui';
import { useDocumentTitle, usePermissao } from 'customHooks';
import { calculateActiveReservations, calculateTotalRevenue, formatCurrency, formatDate } from 'utils/ui';
import { findItemColorOption } from 'utils/itemColors';

import AcoesButton from './AcoesButton';
import Tabs from './Tabs';

const mapItemImages = item => {
  const images = [item.url, item.url_thumbnail].filter(Boolean);
  return [...new Set(images)];
};

const getItemStatus = item => {
  if (!item.ativo) return 'Inativo';
  if (item.is_lavanderia) return 'Em andamento';
  if (item.is_alugado) return 'Reservado';
  return 'Disponível';
};

const getItemCategory = item => {
  if (item.tipo_item === 'ACESSORIO') return 'Acessório';
  if (item.tipo_item === 'VESTIDO_CURTO') return 'Vestido curto';
  return 'Vestido longo';
};

const InfoRow = ({ label, children }) => (
  <Grid templateColumns={['1fr', '150px 1fr']} gap={2} alignItems="start">
    <Text color="text.secondary" fontSize="sm">
      {label}
    </Text>
    <Box color="text.primary" fontWeight="600">
      {children || '-'}
    </Box>
  </Grid>
);

const ColorValue = ({ color }) => {
  const colorOption = findItemColorOption(color);
  return (
    <HStack>
      {colorOption && (
        <Box
          boxSize={3}
          rounded="full"
          bg={colorOption.color}
          border="1px solid"
          borderColor={colorOption.borderColor || 'gray.300'}
        />
      )}
      <Text>{color || '-'}</Text>
    </HStack>
  );
};

const Item = () => {
  const { id } = useParams();
  const history = useNavigate();
  const { data: item, status } = useGetItem(id);
  const { data: reservas } = useGetItensReservas({ id, page: 1 });
  const { isLoading, value } = usePermissao('item.change_item');
  useDocumentTitle(status === 'success' ?item.data.referencia : 'Item');

  if (status === 'loading' || isLoading) {
    return (
      <Stack spacing={6} p={6}>
        <LoadingSkeleton type="profile" />
        <LoadingSkeleton rows={6} />
      </Stack>
    );
  }

  if (status === 'error') {
    return <DisplayText>Não foi possível carregar o item.</DisplayText>;
  }

  const {
    ativo,
    is_alugado,
    is_lavanderia,
    referencia,
    anunciante,
    anunciante_nome,
    valor_aluguel,
    valor_caucao,
    valor_lavanderia,
    data_entrada,
    tamanho,
    marca,
    descricao,
    cor
  } = item.data;
  const reservationResults = reservas?.data?.results || [];
  const statusLabel = getItemStatus(item.data);
  const images = mapItemImages(item.data);

  return (
    <Stack spacing={6} p={6}>
      <PageHeader
        title={referencia}
        description="Detalhes do item"
        backLabel="Voltar para itens"
        onBack={() => history('/itens')}
        secondaryActions={
          value && (
            <HStack>
              <Button as={RouterLink} to={`/aluguel/form?item=${id}`} leftIcon={<FaPlus />}>
                Criar reserva
              </Button>
              <Button as={RouterLink} to="form" variant="outline" leftIcon={<FaEdit />}>
                Editar
              </Button>
              <AcoesButton data={item.data} />
            </HStack>
          )
        }
      />
      {!ativo && (
        <Alert status="info">
          <AlertIcon />
          Esse item esta desativado.
        </Alert>
      )}
      {is_alugado && (
        <Alert status="warning">
          <AlertIcon />
          Esse item esta alugado.
        </Alert>
      )}
      {is_lavanderia && (
        <Alert status="warning">
          <AlertIcon />
          Esse item esta na lavanderia.
        </Alert>
      )}
      <Grid templateColumns={['1fr', '1fr', '360px 1fr']} gap={6} alignItems="start">
        <Stack spacing={5}>
          <SectionCard>
            <ImageGallery images={images} alt={referencia} />
            <Divider />
            <HStack justify="space-between">
              <StatusBadge status={statusLabel} />
              <Text color="text.secondary" fontSize="sm">
                Pronto para locação
              </Text>
            </HStack>
            <Stack spacing={2}>
              <Text color="text.secondary" fontSize="sm" fontWeight="700">
                Tags rapidas
              </Text>
              <HStack wrap="wrap">
                <CategoryBadge category={getItemCategory(item.data)} />
                {cor && <CategoryBadge category={cor}>{cor}</CategoryBadge>}
                {valor_aluguel && <CategoryBadge category="Premium">Premium</CategoryBadge>}
              </HStack>
            </Stack>
          </SectionCard>
        </Stack>
        <Stack spacing={5}>
          <SimpleGrid columns={[1, 1, 3]} spacing={4}>
            <MetricCard
              icon={FaCalendarAlt}
              title="Total de reservas"
              value={reservas?.data?.count ?? '-'}
              description="Historico do item"
            />
            <MetricCard
              icon={FaDollarSign}
              title="Total faturado"
              value={reservationResults.length ?formatCurrency(calculateTotalRevenue(reservationResults)) : '-'}
              description="Pagina atual"
            />
            <MetricCard
              icon={FaTshirt}
              title="Reservas ativas"
              value={reservationResults.length ?calculateActiveReservations(reservationResults) : '-'}
              description="Em andamento"
            />
          </SimpleGrid>
          <SimpleGrid columns={[1, 1, 2]} spacing={5}>
            <SectionCard title="Informações do item" icon={FaTag}>
              <Stack spacing={3}>
                <InfoRow label="Referência">{referencia}</InfoRow>
                <InfoRow label="Categoria">{getItemCategory(item.data)}</InfoRow>
                <InfoRow label="Anunciante">
                  {anunciante ?(
                    <Text as={RouterLink} to={`/anunciantes/${anunciante}`} color="brand.500">
                      {anunciante_nome}
                    </Text>
                  ) : (
                    anunciante_nome
                  )}
                </InfoRow>
                <InfoRow label="Cor">
                  <ColorValue color={cor} />
                </InfoRow>
                <InfoRow label="Tamanho">{tamanho}</InfoRow>
              </Stack>
            </SectionCard>
            <SectionCard title="Descrição" icon={FaInfoCircle}>
              <Text color="text.primary">{descricao || 'Nenhuma descrição registrada.'}</Text>
            </SectionCard>
            <SectionCard title="Lavanderia e conservacao" icon={FaTshirt}>
              <Stack spacing={3}>
                <InfoRow label="Estado atual">{is_lavanderia ?'Na lavanderia' : 'Excelente'}</InfoRow>
                <InfoRow label="Valor lavanderia">{valor_lavanderia ?formatCurrency(valor_lavanderia) : '-'}</InfoRow>
                <InfoRow label="Cuidados">Lavar a seco. Evitar atrito em superficies asperas. Guardar pendurado.</InfoRow>
              </Stack>
            </SectionCard>
            <SectionCard title="Caracteristicas" icon={FaInfoCircle}>
              <Stack spacing={3}>
                <InfoRow label="Marca">{marca}</InfoRow>
                <InfoRow label="Entrada">{data_entrada ?formatDate(data_entrada) : '-'}</InfoRow>
                <InfoRow label="Valor do aluguel">{valor_aluguel ?formatCurrency(valor_aluguel) : '-'}</InfoRow>
                <InfoRow label="Caução">{valor_caucao ?formatCurrency(valor_caucao) : '-'}</InfoRow>
              </Stack>
            </SectionCard>
          </SimpleGrid>
        </Stack>
      </Grid>
      <SectionCard>
        <Tabs />
      </SectionCard>
    </Stack>
  );
};

export default Item;
