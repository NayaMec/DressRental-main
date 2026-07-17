import React from 'react';
import { useNavigate, useParams } from 'react-router-dom';
import { Controller, useFormContext } from 'react-hook-form';
import {
  Alert,
  AlertIcon,
  Badge,
  Box,
  Button,
  Checkbox,
  Grid,
  HStack,
  Image,
  Input,
  SimpleGrid,
  Stack,
  Text
} from '@chakra-ui/react';
import { FaCamera, FaCheckCircle, FaClipboardList, FaDollarSign, FaInfoCircle, FaTag } from 'react-icons/fa';
import * as yup from 'yup';
import isEmpty from 'lodash/isEmpty';

import { useGetItem, usePostItem, usePutItem } from 'actions/itens';
import { useGetAnunciante } from 'actions/anunciantes';
import { useGetOptionsAnunciantes } from 'actions/options';
import {
  Form,
  FormControlInput,
  FormControlInputDate,
  FormControlRadio,
  FormControlDropzone,
  FormControlSelect,
  FormControlTextarea,
  FormInputCurrency,
  useWatch
} from 'components/form';
import {
  AvatarInitials,
  ChecklistCard,
  ColorPicker,
  DisplayText,
  PageHeader,
  SectionCard,
  SizeSelector
} from 'components/ui';
import { useDocumentTitle } from 'customHooks';
import { findItemColorOption, itemColorOptions } from 'utils/itemColors';
import {
  prepareInputValues,
  prepareInputDateValue,
  prepareInputCurrencyValue,
  prepareOutputValues,
  prepareOutputDateValue,
  prepareOutputCurrencyValue
} from 'utils/form';
import { calculateFormProgress } from 'utils/ui';

const defaultValues = {
  tipo_item: '',
  referencia: '',
  tamanho: '',
  marca: '',
  cor: '',
  descricao: '',
  url: null,
  anunciante: null,
  valor_aluguel: '',
  valor_caucao: '',
  data_entrada: ''
};

const requiredFields = ['tipo_item', 'referencia', 'anunciante', 'valor_aluguel', 'valor_caucao', 'data_entrada'];
const sizeOptions = ['PP', 'P', 'M', 'G', 'GG', '34', '36', '38', '40', '42', '44', '46', '48', '50'].map(size => ({
  value: size,
  label: size
}));

const validationSchema = yup.object().shape({
  tipo_item: yup
    .string()
    .required()
    .notOneOf(['X'], 'Tipo é um campo obrigatório')
    .label('Tipo'),
  referencia: yup.string().required().label('Referência'),
  anunciante: yup.object().nullable().required().label('Anunciante'),
  valor_aluguel: yup.string().required().label('Aluguel'),
  valor_caucao: yup.string().required().label('Caução'),
  data_entrada: yup
    .string()
    .label('Data de Entrada')
    .matches(/^\d{4}-\d{2}-\d{2}$/, {
      message: 'Data de Entrada deve corresponder ao formato DD/MM/YYYY',
      excludeEmptyString: true
    })
});

const FormSection = ({ label, children }) => (
  <Stack spacing={2}>
    <Text color="text.secondary" fontSize="sm" fontWeight="700">
      {label}
    </Text>
    {children}
  </Stack>
);

const FormColorPicker = ({ name }) => {
  const { control } = useFormContext();
  return (
    <Controller
      name={name}
      control={control}
      render={({ field }) => (
        <ColorPicker
          options={itemColorOptions}
          value={field.value && field.value.value ?field.value.value : field.value}
          onChange={value => field.onChange(findItemColorOption(value) || '')}
        />
      )}
    />
  );
};

const FormSizeSelector = ({ name }) => {
  const { control } = useFormContext();
  return (
    <Controller
      name={name}
      control={control}
      render={({ field }) => <SizeSelector options={sizeOptions} value={field.value} onChange={field.onChange} />}
    />
  );
};

const ItemPreview = ({ item }) => {
  const values = useWatch();
  const preview = values.url && values.url.preview ?values.url.preview.preview : item?.url_thumbnail;
  const referencia = values.referencia || item?.referencia || 'Novo item';
  const checklistItems = [
    { label: 'Informações do item', done: Boolean(values.tipo_item && values.referencia && values.anunciante) },
    { label: 'Descrição', done: Boolean(values.descricao) },
    { label: 'Financeiro e disponibilidade', done: Boolean(values.valor_aluguel && values.valor_caucao && values.data_entrada) },
    { label: 'Foto / galeria', done: Boolean(values.url || item?.url_thumbnail) },
    { label: 'Revisao final', done: requiredFields.every(field => Boolean(values[field])) }
  ];
  const progress = calculateFormProgress(values, requiredFields);

  return (
    <Stack spacing={5} position="sticky" top="88px">
      <SectionCard title="Resumo do item">
        <Stack align="center" spacing={3}>
          <Box bg="brand.50" borderRadius="lg" overflow="hidden" w="100%" minH="170px" display="grid" placeItems="center">
            {preview ?(
              <Image src={preview} alt={referencia} maxH="180px" objectFit="contain" fallbackSrc="/static/img/item/default.png" />
            ) : (
              <AvatarInitials name={referencia} size="lg" />
            )}
          </Box>
          <Text fontWeight="700">{referencia}</Text>
          <Badge colorScheme="green">Disponível para locação</Badge>
        </Stack>
      </SectionCard>
      <ChecklistCard title="Checklist de preenchimento" progress={progress} items={checklistItems} />
      <SectionCard title="Dica de qualidade" icon={FaCamera}>
        <Stack color="text.secondary" fontSize="sm" spacing={2}>
          <Text>Fotos nítidas e bem iluminadas aumentam as chances de aluguel.</Text>
          <Text>Use luz natural, mostre frente/costas e evite filtros muito fortes.</Text>
        </Stack>
      </SectionCard>
    </Stack>
  );
};

const ItemFormContent = ({ anunciantes, isLoadingAnunciantes, anunciante, isEditing, isSaving, item }) => (
  <Grid templateColumns={['1fr', '1fr', '1fr 300px']} gap={6} alignItems="start" w="100%">
    <Stack spacing={5}>
      <SectionCard title="Informações do item" icon={FaTag}>
        <SimpleGrid columns={[1, 1, 2]} spacing={4}>
          <FormControlInput label="Nome do item" name="referencia" />
          <FormControlInput label="Marca" name="marca" />
        </SimpleGrid>
        <FormControlRadio
          label="Tipo"
          name="tipo_item"
          isDisabled={isEditing}
          options={[
            { value: 'VESTIDO_LONGO', label: 'Vestido Longo' },
            { value: 'VESTIDO_CURTO', label: 'Vestido Curto' },
            { value: 'ACESSORIO', label: 'Acessório' }
          ]}
        />
        <SimpleGrid columns={[1, 1, 2]} spacing={5}>
          <FormSection label="Cor">
            <FormColorPicker name="cor" />
          </FormSection>
          <FormSection label="Tamanho">
            <FormSizeSelector name="tamanho" />
          </FormSection>
        </SimpleGrid>
        <FormControlSelect
          label="Anunciante"
          name="anunciante"
          isLoading={isLoadingAnunciantes}
          isDisabled={Boolean(anunciante)}
          options={
            !isLoadingAnunciantes &&
            anunciantes.data.map(({ id, nome }) => ({
              value: id,
              label: nome
            }))
          }
          maxW={360}
          selectFirst={false}
        />
      </SectionCard>
      <SectionCard title="Descrição" icon={FaInfoCircle}>
        <FormControlTextarea label="Características" name="descricao" rows="4" style={{ height: 'auto' }} />
      </SectionCard>
      <SectionCard title="Foto / galeria" icon={FaCamera}>
        <FormControlDropzone label="Foto principal" name="url" width="100%" />
        <Text color="text.secondary" fontSize="sm">
          Recomendamos pelo menos uma foto em boa iluminação. A API atual aceita uma imagem principal por item.
        </Text>
      </SectionCard>
      <SectionCard title="Financeiro e disponibilidade" icon={FaDollarSign}>
        <SimpleGrid columns={[1, 1, 3]} spacing={4}>
          <FormControlInputDate label="Data de Entrada" name="data_entrada" />
          <FormControlInput label="Valor do aluguel" leftAddon="R$" inputComponent={FormInputCurrency} name="valor_aluguel" />
          <FormControlInput label="Caução" leftAddon="R$" inputComponent={FormInputCurrency} name="valor_caucao" />
        </SimpleGrid>
        <SimpleGrid columns={[1, 1, 3]} spacing={4}>
          <FormSection label="Valor de venda">
            <Input isDisabled placeholder="Opcional em futura versao" />
          </FormSection>
          <FormSection label="Disponível para aluguel">
            <Checkbox isChecked isReadOnly colorScheme="red">Sim</Checkbox>
          </FormSection>
          <FormSection label="Disponível para venda">
            <Checkbox isDisabled>Opcional</Checkbox>
          </FormSection>
        </SimpleGrid>
        <Alert status="info">
          <AlertIcon />
          A disponibilidade operacional continua sendo calculada por reservas, lavanderia e status do item.
        </Alert>
      </SectionCard>
      <SectionCard title="Detalhes adicionais" icon={FaClipboardList}>
        <SimpleGrid columns={[1, 1, 3]} spacing={4}>
          <FormSection label="Material / tecido">
            <Input isDisabled placeholder="Não enviado para API atual" />
          </FormSection>
          <FormSection label="Tags rápidas">
            <HStack wrap="wrap">
              {['Formandas', 'Festa', 'Premium'].map(tag => (
                <Badge key={tag} colorScheme="red" variant="subtle">{tag}</Badge>
              ))}
            </HStack>
          </FormSection>
          <FormSection label="Observações internas">
            <Input isDisabled placeholder="Não enviado para API atual" />
          </FormSection>
        </SimpleGrid>
      </SectionCard>
      <SectionCard>
        <HStack justify="center" spacing={4} wrap="wrap">
          <Button variant="outline" onClick={() => window.history.back()}>
            Cancelar
          </Button>
          <Button variant="outline" leftIcon={<FaCheckCircle />} type="submit" isLoading={isSaving}>
            Salvar rascunho
          </Button>
          <Button leftIcon={<FaCheckCircle />} type="submit" isLoading={isSaving}>
            Salvar item
          </Button>
        </HStack>
      </SectionCard>
    </Stack>
    <ItemPreview item={item} />
  </Grid>
);

const Formulario = () => {
  const history = useNavigate();
  const { id, idAnunciante } = useParams();
  const { mutateAsync: criarItem, status: statusCriar } = usePostItem();
  const { mutateAsync: editarItem, status: statusEditar } = usePutItem(id);
  const { data: item, status } = useGetItem(id, false);
  const { data: anunciante } = useGetAnunciante(idAnunciante);
  const { data: anunciantes, status: statusAnunciantes } = useGetOptionsAnunciantes();

  const isLoadingAnunciantes = statusAnunciantes === 'loading';
  const isEditing = Boolean(id);
  const isSaving = statusEditar === 'loading' || statusCriar === 'loading';
  useDocumentTitle(isEditing ?'Editar Item' : 'Novo Item');

  if (isEditing && status === 'loading') return <DisplayText>Carregando...</DisplayText>;
  if (statusAnunciantes === 'loading') return <DisplayText>Carregando...</DisplayText>;

  let inputValues = {};
  if (item) {
    inputValues = prepareInputValues(item.data);
    if (item.data.url_thumbnail && item.data.url_thumbnail !== '/static/img/item/default.png') {
      inputValues.url = {
        preview: {
          preview: item.data.url_thumbnail,
          ...item.data.size
        },
        url: item.data.url
      };
    }
    if (item.data.anunciante) {
      inputValues.anunciante = {
        value: item.data.anunciante,
        label: item.data.anunciante_nome
      };
    }
    inputValues.valor_aluguel = prepareInputCurrencyValue(item.data.valor_aluguel);
    inputValues.valor_caucao = prepareInputCurrencyValue(item.data.valor_caucao);
    inputValues.data_entrada = prepareInputDateValue(item.data.data_entrada);
    inputValues.cor = findItemColorOption(item.data.cor);
  }

  const inicialData = !isEditing ?{ ...defaultValues } : inputValues;

  if (anunciante) {
    inicialData.anunciante = {
      value: anunciante.data.id,
      label: anunciante.data.nome
    };
  }

  const onSubmit = async data => {
    const outputValues = prepareOutputValues(data, '');

    if (!isEmpty(outputValues.anunciante)) {
      outputValues.anunciante = outputValues.anunciante.value;
    }
    if (!isEmpty(outputValues.cor)) {
      outputValues.cor = outputValues.cor.value;
    }

    outputValues.data_entrada = prepareOutputDateValue(outputValues.data_entrada) || '';
    outputValues.valor_aluguel = prepareOutputCurrencyValue(outputValues.valor_aluguel);
    outputValues.valor_caucao = prepareOutputCurrencyValue(outputValues.valor_caucao);

    if (!outputValues.url) {
      outputValues.url = '';
    } else if (outputValues.url.name === '') {
      outputValues.url = null;
    } else if (outputValues.url.preview) {
      outputValues.url = null;
    }

    const formData = new FormData();
    for (const [key, value] of Object.entries(outputValues)) {
      if (value !== null) {
        formData.append(key, value);
      }
    }

    const criarEditar = isEditing ?editarItem : criarItem;
    const { data: newData } = await criarEditar({ payload: formData });
    history(`/itens/${newData.id}`);
  };

  return (
    <Stack spacing={6} p={6}>
      <PageHeader
        title="Cadastro de Item"
        description="Cadastre vestidos e acessórios para aluguel de forma rápida e organizada."
        backLabel="Voltar para itens"
        onBack={() => history('/itens')}
      />
      <Form onSubmit={onSubmit} defaultValues={inicialData} validationSchema={validationSchema} w="100%">
        <ItemFormContent
          anunciantes={anunciantes}
          isLoadingAnunciantes={isLoadingAnunciantes}
          anunciante={anunciante}
          isEditing={isEditing}
          isSaving={isSaving}
          item={item?.data}
        />
      </Form>
    </Stack>
  );
};

export default Formulario;
