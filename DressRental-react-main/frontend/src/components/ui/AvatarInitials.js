import React from 'react';
import { Avatar } from '@chakra-ui/react';
import { getInitials } from 'utils/ui';

const AvatarInitials = ({ name, src, ...rest }) => (
  <Avatar name={name} src={src} getInitials={getInitials} bg="brand.50" color="brand.600" {...rest} />
);

export default AvatarInitials;
