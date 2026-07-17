import React from 'react';
import { Button, Flex, Heading, HStack, Stack, Text } from '@chakra-ui/react';
import { FaArrowLeft } from 'react-icons/fa';

const PageHeader = ({
  title,
  description,
  backLabel,
  onBack,
  primaryAction,
  secondaryActions,
  children,
  ...rest
}) => (
  <Flex
    align={['stretch', 'stretch', 'center']}
    direction={['column', 'column', 'row']}
    justify="space-between"
    gap={4}
    {...rest}
  >
    <Stack spacing={1}>
      {backLabel && (
        <Button
          alignSelf="flex-start"
          leftIcon={<FaArrowLeft />}
          size="sm"
          variant="outline"
          colorScheme="blue"
          onClick={onBack}
        >
          {backLabel}
        </Button>
      )}
      <Heading size="xl" color="text.primary">
        {title}
      </Heading>
      {description && (
        <Text color="text.secondary" fontSize="sm">
          {description}
        </Text>
      )}
    </Stack>
    <HStack justify={['flex-start', 'flex-start', 'flex-end']} spacing={3}>
      {secondaryActions}
      {primaryAction}
      {children}
    </HStack>
  </Flex>
);

export default PageHeader;
