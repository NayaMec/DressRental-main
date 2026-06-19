import React from 'react';
import { Tag } from '@chakra-ui/react';
import { getStatusVariant, safeText } from 'utils/ui';

const StatusColor = {
  ANDAMENTO: 'orange',
  AGENDADO: 'blue',
  FINALIZADO: 'green'
};

const StatusLabel = {
  ANDAMENTO: 'Andamento',
  AGENDADO: 'Agendado',
  FINALIZADO: 'Finalizado'
};

const StatusLavanderia = ({ value, ...rest }) => {
  return (
    <Tag colorScheme={StatusColor[value] || getStatusVariant(value)} {...rest}>
      {StatusLabel[value] || safeText(value)}
    </Tag>
  );
};

export default StatusLavanderia;
