import React from 'react';
import { Text } from '@chakra-ui/react';
import { formatCurrency, safeCurrency } from 'utils/ui';


const CurrencyText = ({ value, ...rest }) => {
  let color = "green.500";
  value = safeCurrency(value);
  if (value < 0){
    value = -value;
    color = 'red.500'; 
  }
  return (  
    <Text color={color} as="span" {...rest}>
      {formatCurrency(value)}
    </Text>
  );
};

export default CurrencyText;
