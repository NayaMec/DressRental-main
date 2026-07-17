import React from 'react';
import { useNavigate, useParams } from 'react-router-dom';
import { Box, Button, Flex, Grid, Link, SimpleGrid, Stack, Text } from '@chakra-ui/react';
import { FaArrowLeft, FaEnvelope, FaFacebookF, FaPhone, FaRegUser, FaWhatsapp } from 'react-icons/fa';
import get from 'lodash/get';

import { useGetCliente } from 'actions/clientes';
import {
  AvatarInitials,
  CategoryBadge,
  DisplayText,
  LoadingSkeleton,
  MetricCard,
  PageHeader,
  SectionCard,
  StatusBadge
} from 'components/ui';
import { useDocumentTitle, usePermissao } from 'customHooks';
import { formatDate, formatPhone } from 'utils/ui';

import AcoesButton from './AcoesButton';
import Tabs from './Tabs';

const IconText = ({ icon, to, children, ...rest }) => {
  if (!children) return null;

  return (
    <Flex align="center" color="text.secondary" gap={2} fontSize="sm" minW={0} {...rest}>
      <Box as={icon} color="text.secondary" flexShrink={0} />
      {to ?(
        <Link color="brand.500" target="_blank" href={to} minW={0} wordBreak="break-word">
          {children}
        </Link>
      ) : (
        <Text minW={0} wordBreak="break-word">{children}</Text>
      )}
    </Flex>
  );
};

const InfoRow = ({ label, value }) => (
  <Flex justify="space-between" gap={4} py={1} minW={0}>
    <Text color="text.secondary" fontSize="sm" flexShrink={0}>
      {label}
    </Text>
    <Text color="text.primary" fontSize="sm" fontWeight="600" textAlign="right" minW={0} wordBreak="break-word">
      {value || '-'}
    </Text>
  </Flex>
);

const Cliente = () => {
  const { id } = useParams();
  const history = useNavigate();
  const { data: cliente, status, error } = useGetCliente(id);
  useDocumentTitle(status === 'success' ?cliente.data.nome : 'Clientes');
  const { isLoading, value } = usePermissao('cliente.change_cliente');

  if (status === 'loading' || isLoading) {
    return (
      <Stack p={{ base: 3, md: 6 }}>
        <LoadingSkeleton type="profile" />
      </Stack>
    );
  }

  if (status === 'error') {
    return <DisplayText>{get(error, 'response.data.detail')}</DisplayText>;
  }

  const {
    foto_url,
    nome,
    facebook,
    facebook_url,
    email,
    telefone,
    celular,
    rg,
    cpf,
    data_nascimento,
    profissao,
    empresa,
    logradouro,
    bairro,
    cidade,
    uf,
    cep,
    data_medida,
    altura,
    busto,
    cintura,
    quadril,
    ombro_chao,
    altura_salto,
    cores,
    p_sugestoes
  } = cliente.data;

  return (
    <Stack spacing={6} p={{ base: 3, md: 6 }} minW={0}>
      <PageHeader
        title={nome}
        description="Perfil do cliente"
        secondaryActions={
          <Button
            leftIcon={<FaArrowLeft />}
            size="sm"
            variant="outline"
            colorScheme="blue"
            onClick={() => history('/clientes')}
          >
            Voltar para clientes
          </Button>
        }
      >
        {value && <AcoesButton cliente={cliente.data} />}
      </PageHeader>

      <Grid templateColumns={['1fr', '1fr', '280px minmax(0, 1fr)']} gap={6} alignItems="start" minW={0}>
        <Stack spacing={5} minW={0}>
          <SectionCard>
            <Stack align="center" spacing={4}>
              <AvatarInitials name={nome} src={foto_url} size="2xl" />
              <StatusBadge status="Ativo">Cliente ativo</StatusBadge>
            </Stack>
            <Stack spacing={3}>
              <IconText icon={FaEnvelope}>{email}</IconText>
              <IconText icon={FaPhone}>{formatPhone(telefone)}</IconText>
              <IconText icon={FaWhatsapp}>{formatPhone(celular)}</IconText>
              <IconText icon={FaFacebookF} to={facebook_url}>
                {facebook}
              </IconText>
            </Stack>
            {cores && cores.length > 0 && (
              <Flex gap={2} wrap="wrap">
                {cores.map(cor => (
                  <CategoryBadge key={cor} category={cor} />
                ))}
              </Flex>
            )}
          </SectionCard>

          <SectionCard title="Resumo do cliente">
            <InfoRow label="Total de aluguéis" value="-" />
            <InfoRow label="Ticket médio" value="-" />
            <InfoRow label="Último aluguel" value="-" />
          </SectionCard>
        </Stack>

        <Stack spacing={5} minW={0}>
          <SimpleGrid columns={[1, 1, 3]} spacing={5}>
            <SectionCard title="Informações pessoais" icon={FaRegUser}>
              <InfoRow label="RG" value={rg} />
              <InfoRow label="CPF" value={cpf} />
              <InfoRow label="Data de nascimento" value={formatDate(data_nascimento)} />
              <InfoRow label="Profissão" value={profissao} />
              <InfoRow label="Empresa" value={empresa} />
            </SectionCard>

            <SectionCard title="Contato" icon={FaPhone}>
              <InfoRow label="Telefone" value={formatPhone(telefone)} />
              <InfoRow label="Celular" value={formatPhone(celular)} />
              <InfoRow label="E-mail" value={email} />
            </SectionCard>

            <SectionCard title="Endereço">
              <InfoRow label="Logradouro" value={logradouro} />
              <InfoRow label="Bairro" value={bairro} />
              <InfoRow label="Cidade / UF" value={`${cidade || ''}${uf ?` / ${uf}` : ''}`} />
              <InfoRow label="CEP" value={cep} />
            </SectionCard>
          </SimpleGrid>

          <SimpleGrid columns={[1, 1, 2]} spacing={5}>
            <SectionCard title="Medidas">
              <InfoRow label="Data da coleta" value={formatDate(data_medida)} />
              <InfoRow label="Altura total" value={altura} />
              <InfoRow label="Busto" value={busto} />
              <InfoRow label="Cintura" value={cintura} />
              <InfoRow label="Quadril" value={quadril} />
              <InfoRow label="Ombro ao chão" value={ombro_chao} />
              <InfoRow label="Altura do salto" value={altura_salto} />
            </SectionCard>

            <SectionCard title="Preferências / Observações">
              <Text color="text.secondary" whiteSpace="pre-wrap">
                {p_sugestoes || 'Nenhuma observação registrada.'}
              </Text>
            </SectionCard>
          </SimpleGrid>

          <SimpleGrid columns={[1, 2, 4]} spacing={4}>
            <MetricCard title="Total de aluguéis" value="-" flex="1" />
            <MetricCard title="Ticket médio" value="-" flex="1" />
            <MetricCard title="Total gasto" value="-" flex="1" />
            <MetricCard title="Reservas ativas" value="-" flex="1" />
          </SimpleGrid>

          <SectionCard>
            <Tabs cliente={cliente.data} />
          </SectionCard>
        </Stack>
      </Grid>
    </Stack>
  );
};

export default Cliente;
