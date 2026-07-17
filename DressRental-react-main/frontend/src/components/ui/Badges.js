import React from 'react';
import { Badge } from '@chakra-ui/react';
import { getCategoryVariant, getStatusVariant } from 'utils/ui';

const variantStyles = {
  green: { bg: 'green.100', color: 'green.700' },
  blue: { bg: 'blue.100', color: 'blue.700' },
  orange: { bg: 'orange.100', color: 'orange.700' },
  red: { bg: 'red.100', color: 'red.700' },
  purple: { bg: 'purple.100', color: 'purple.700' },
  pink: { bg: 'brand.50', color: 'brand.600' },
  gray: { bg: 'gray.100', color: 'gray.700' },
  yellow: { bg: 'yellow.100', color: 'yellow.700' }
};

export const StatusBadge = ({ status, children, ...rest }) => {
  const variant = getStatusVariant(status);
  return (
    <Badge {...variantStyles[variant.color]} {...rest}>
      {children || variant.label}
    </Badge>
  );
};

export const CategoryBadge = ({ category, children, ...rest }) => {
  const variant = getCategoryVariant(category);
  return (
    <Badge {...variantStyles[variant.color]} {...rest}>
      {children || variant.label}
    </Badge>
  );
};
