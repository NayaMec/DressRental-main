import React from 'react';
import { useNavigate, useParams } from 'react-router-dom';
import { Box, Button, Grid, SimpleGrid, Stack, Text } from '@chakra-ui/react';
import {
  FaArrowLeft,
  FaExternalLinkAlt,
  FaLock,
  FaMapMarkerAlt,
  FaPhone,
  FaRegFileAlt,
  FaRegUser,
  FaRuler
} from 'react-icons/fa';
import * as yup from 'yup';
import isEmpty from 'lodash/isEmpty';

import { useGetCliente, usePostCliente, usePutCliente } from 'actions/clientes';
import { useGetUfs } from 'actions/ufs';
import {
  Form,
  FormGroupButton,
  FormControl,
  FormLabel,
  FormInput,
  FormInputMask,
  FormInputPhone,
  FormControlInputCurrency,
  FormControlInput,
  FormControlInputMask,
  FormControlInputDate,
  FormControlSelect
} from 'components/form';
import {
  AvatarInitials,
  ChecklistCard,
  DisplayText,
  PageHeader,
  SectionCard
} from 'components/ui';
import { useDocumentTitle } from 'customHooks';
import {
  prepareInputValues,
  prepareInputDateValue,
  prepareInputBooleanValue,
  prepareInputCurrencyValue,
  prepareOutputValues,
  prepareOutputCurrencyValue,
  prepareOutputDateValue
} from 'utils/form';
import { calculateFormProgress } from 'utils/ui';

const validationSchema = yup.object().shape({
  nome: yup.string().required().label('Nome'),
  cpf: yup.string().matches(/^\d{3}\.\d{3}\.\d{3}-\d{2}$/, {
    message: 'CPF deve corresponder ao formato 999.999.999-99',
    excludeEmptyString: true
  }),
  data_nascimento: yup.string().matches(/^\d{4}-\d{2}-\d{2}$/, {
    message: 'Data de Nascimento deve corresponder ao formato DD/MM/YYYY',
    excludeEmptyString: true
  }),
  data_medida: yup.string().matches(/^\d{4}-\d{2}-\d{2}$/, {
    message: 'Data de Medida deve corresponder ao formato DD/MM/YYYY',
    excludeEmptyString: true
  }),
  telefone: yup.string().matches(/^\(\d{2}\)\s\d{4}-\d{4}$/, {
    message: 'Fixo deve corresponder ao formato (99) 9999-9999',
    excludeEmptyString: true
  }),
  celular: yup.string().matches(/^\(\d{2}\)\s\d{5}-\d{4}$/, {
    message: 'Celular deve corresponder ao formato (99) 99999-9999',
    excludeEmptyString: true
  }),
  uf: yup.object().nullable().required().label('UF'),
  cep: yup.string().matches(/^\d{5}-\d{3}$/, {
    message: 'CEP deve corresponder ao formato 99999-999',
    excludeEmptyString: true
  })
});

const FormControlDocumentos = ({ mb, mr, ...rest }) => (
  <FormControl mb={mb} mr={mr} gridTemplateColumns={['1fr', '1fr', '200px 200px 200px']}>
    <FormLabel>Documentos</FormLabel>
    <FormInput name="rg" placeholder="RG" {...rest} />
    <FormInputMask name="cpf" placeholder="CPF" mask="000.000.000-00" {...rest} />
  </FormControl>
);

const FormControlTelefones = ({ mb, mr }) => (
  <FormControl mb={mb} mr={mr} gridTemplateColumns={['1fr', '1fr', '200px 200px 200px']}>
    <FormLabel>Telefones</FormLabel>
    <FormInputPhone name="telefone" placeholder="Fixo" />
    <FormInputPhone name="celular" placeholder="Celular" />
  </FormControl>
);

const prepareClienteDefaults = cliente => {
  let defaultValues = prepareInputValues(cliente ?cliente.data : {});

  if (defaultValues.data_nascimento) {
    defaultValues.data_nascimento = prepareInputDateValue(defaultValues.data_nascimento);
  }

  if (defaultValues.data_medida) {
    defaultValues.data_medida = prepareInputDateValue(defaultValues.data_medida);
  }

  if (defaultValues.uf) {
    defaultValues = {
      ...defaultValues,
      uf: { label: defaultValues.uf, value: defaultValues.uf }
    };
  }

  defaultValues.altura = prepareInputCurrencyValue(defaultValues.altura);

  if (defaultValues.cores) {
    defaultValues = {
      ...defaultValues,
      cores: defaultValues.cores.map(cor => ({ label: cor, value: cor }))
    };
  }

  defaultValues.p_encontrou = prepareInputBooleanValue(defaultValues.p_encontrou);
  defaultValues.p_ja_alugou_roupas = prepareInputBooleanValue(defaultValues.p_ja_alugou_roupas);
  defaultValues.p_receber_atualizacoes = prepareInputBooleanValue(defaultValues.p_receber_atualizacoes);
  defaultValues.p_alugaria_pela_net = prepareInputBooleanValue(defaultValues.p_alugaria_pela_net);

  return defaultValues;
};

const Formulario = () => {
  const history = useNavigate();
  const { id } = useParams();
  const [submitMode, setSubmitMode] = React.useState('save');
  const { data: cliente, status: statusCliente } = useGetCliente(id);
  const { data: ufs, status: statusUfs } = useGetUfs();
  const { mutateAsync: criarCliente, status: statusCriar } = usePostCliente();
  const { mutateAsync: editarCliente, status: statusEditar } = usePutCliente(id);

  const isEditing = Boolean(id);
  useDocumentTitle(isEditing ?'Editar Cliente' : 'Nova Cliente');
  const isLoadingCliente = statusCliente === 'loading';
  const isLoadingUfs = statusUfs === 'loading';

  const onSubmit = async data => {
    const outputValues = prepareOutputValues(data);

    if (!isEmpty(outputValues.data_nascimento)) {
      outputValues.data_nascimento = prepareOutputDateValue(outputValues.data_nascimento);
    }

    if (!isEmpty(outputValues.data_medida)) {
      outputValues.data_medida = prepareOutputDateValue(outputValues.data_medida);
    }

    if (!isEmpty(outputValues.uf)) outputValues.uf = outputValues.uf.value;

    outputValues.altura = prepareOutputCurrencyValue(outputValues.altura);

    if (!isEmpty(outputValues.cores)) {
      outputValues.cores = outputValues.cores.map(cor => cor.value);
    }

    const criarEditar = isEditing ?editarCliente : criarCliente;
    const { data: newData } = await criarEditar(outputValues);

    if (submitMode === 'reservation') {
      history(`/aluguel/cliente/${newData.id}/form`);
    } else {
      history(`/clientes/${newData.id}`);
    }
  };

  if (isEditing && isLoadingCliente) return <DisplayText>Carregando...</DisplayText>;

  const defaultValues = prepareClienteDefaults(cliente);
  const progress = calculateFormProgress(defaultValues, ['nome', 'uf']);
  const isSaving = statusEditar === 'loading' || statusCriar === 'loading';

  const checklistItems = [
    { label: 'Informações pessoais', done: Boolean(defaultValues.nome) },
    { label: 'Contato', done: Boolean(defaultValues.telefone || defaultValues.celular || defaultValues.email) },
    { label: 'Endereço', done: Boolean(defaultValues.uf) },
    { label: 'Medidas', done: Boolean(defaultValues.altura || defaultValues.busto || defaultValues.cintura) },
    { label: 'Arquivos', done: Boolean(defaultValues.url_corpo_inteiro) }
  ];

  return (
    <Box p={6}>
      <PageHeader
        title={isEditing ?cliente.data.nome : 'Cadastro de Cliente'}
        description="Preencha as informações para cadastrar um novo cliente."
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
        mb={6}
      />

      <Form defaultValues={defaultValues} onSubmit={onSubmit} validationSchema={validationSchema}>
        <Grid templateColumns={['1fr', '1fr', '1fr 300px']} gap={6} alignItems="start">
          <Stack spacing={5}>
            <SectionCard title="Informações pessoais" icon={FaRegUser}>
              <SimpleGrid columns={[1, 1, 2]} spacing={4}>
                <FormControlInput label="Nome" name="nome" maxW={400} />
                <FormControlInputDate label="Data de Nascimento" name="data_nascimento" maxW={200} />
              </SimpleGrid>
              <FormControlDocumentos />
              <SimpleGrid columns={[1, 1, 2]} spacing={4}>
                <FormControlInput label="Profissão" name="profissao" maxW={400} />
                <FormControlInput label="Empresa" name="empresa" maxW={400} />
              </SimpleGrid>
            </SectionCard>

            <SectionCard title="Contato" icon={FaPhone}>
              <FormControlTelefones />
              <SimpleGrid columns={[1, 1, 2]} spacing={4}>
                <FormControlInput label="E-mail" name="email" maxW={260} />
                <FormControlInput label="Facebook" leftAddon="facebook.com/" name="facebook" maxW={260} />
              </SimpleGrid>
            </SectionCard>

            <SectionCard title="Endereço" icon={FaMapMarkerAlt}>
              <SimpleGrid columns={[1, 1, 2]} spacing={4}>
                <FormControlInput label="Logradouro" name="logradouro" maxW={400} />
                <FormControlInput label="Bairro" name="bairro" maxW={400} />
                <FormControlInput label="Cidade" name="cidade" maxW={400} />
                <FormControlSelect
                  label="UF"
                  name="uf"
                  isLoading={isLoadingUfs}
                  options={!isLoadingUfs && ufs.data.map(uf => ({ value: uf, label: uf }))}
                  maxW={150}
                />
                <FormControlInputMask label="CEP" name="cep" maxW={200} mask="00000-000" />
              </SimpleGrid>
            </SectionCard>

            <SectionCard title="Medidas" icon={FaRuler}>
              <SimpleGrid columns={[1, 2, 4]} spacing={4}>
                <FormControlInputDate label="Data" name="data_medida" maxW={200} />
                <FormControlInputCurrency label="Altura Total" name="altura" maxW={100} />
                <FormControlInput label="Busto" name="busto" maxW={100} />
                <FormControlInput label="Cintura" name="cintura" maxW={100} />
                <FormControlInput label="Quadril" name="quadril" maxW={100} />
                <FormControlInput label="Ombro ao Chão" name="ombro_chao" maxW={100} />
                <FormControlInput label="Altura do Salto" name="altura_salto" maxW={100} />
              </SimpleGrid>
            </SectionCard>

            <SectionCard title="Arquivos" icon={FaRegFileAlt}>
              <FormControlInput
                leftAddon={<FaExternalLinkAlt />}
                label="Foto/Vídeo de Corpo Inteiro"
                name="url_corpo_inteiro"
                maxW={400}
              />
            </SectionCard>
          </Stack>

          <Stack spacing={5}>
            <SectionCard title="Resumo do cadastro">
              <Stack align="center" spacing={3}>
                <AvatarInitials name={defaultValues.nome || 'Cliente'} src={defaultValues.foto_url} size="xl" />
                <Text color="text.secondary" fontSize="sm" textAlign="center">
                  {progress}% dos campos obrigatórios preenchidos
                </Text>
              </Stack>
            </SectionCard>
            <ChecklistCard title="Checklist de preenchimento" progress={progress} items={checklistItems} />
            <SectionCard title="Seus dados estão seguros" icon={FaLock}>
              <Text color="text.secondary" fontSize="sm">
                As informações são usadas apenas para fins operacionais da loja.
              </Text>
            </SectionCard>
          </Stack>
        </Grid>

        <FormGroupButton>
          <Button size="sm" variant="outline" onClick={() => history('/clientes')}>
            Cancelar
          </Button>
          <Button
            size="sm"
            colorScheme="blue"
            type="submit"
            loadingText="Salvando"
            onClick={() => setSubmitMode('save')}
            isLoading={isSaving}
          >
            Salvar cliente
          </Button>
          <Button
            size="sm"
            colorScheme="blue"
            type="submit"
            loadingText="Salvando"
            onClick={() => setSubmitMode('reservation')}
            isLoading={isSaving}
          >
            Salvar e criar reserva
          </Button>
        </FormGroupButton>
      </Form>
    </Box>
  );
};

export default Formulario;
