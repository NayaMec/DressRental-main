import React from 'react';
import { Flex, Progress, Stack, Text } from '@chakra-ui/react';
import { FaCheckCircle, FaRegCircle } from 'react-icons/fa';
import SectionCard from './SectionCard';

const ChecklistCard = ({ title = 'Checklist', items = [], progress }) => (
  <SectionCard title={title}>
    {typeof progress === 'number' && <Progress colorScheme="red" size="sm" rounded="full" value={progress} />}
    <Stack spacing={3}>
      {items.map(item => (
        <Flex key={item.label} align="center" color={item.done ?'green.500' : 'text.muted'} gap={2}>
          {item.done ?<FaCheckCircle /> : <FaRegCircle />}
          <Text color="text.primary" fontSize="sm">
            {item.label}
          </Text>
        </Flex>
      ))}
    </Stack>
  </SectionCard>
);

export default ChecklistCard;
