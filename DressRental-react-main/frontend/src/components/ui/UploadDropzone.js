import React from 'react';
import { Box, Stack, Text } from '@chakra-ui/react';
import { FaCloudUploadAlt } from 'react-icons/fa';

const UploadDropzone = ({ title = 'Clique ou arraste o arquivo aqui', description, error, ...rest }) => (
  <Stack
    align="center"
    justify="center"
    border="1px dashed"
    borderColor={error ?'semantic.error' : 'brand.300'}
    bg="brand.50"
    borderRadius="lg"
    color={error ?'semantic.error' : 'brand.500'}
    minH="140px"
    p={5}
    textAlign="center"
    {...rest}
  >
    <Box as={FaCloudUploadAlt} boxSize={7} />
    <Text color="text.primary" fontWeight="600">
      {title}
    </Text>
    {description && (
      <Text color="text.secondary" fontSize="sm">
        {description}
      </Text>
    )}
    {error && (
      <Text color="semantic.error" fontSize="sm">
        {error}
      </Text>
    )}
  </Stack>
);

export default UploadDropzone;
