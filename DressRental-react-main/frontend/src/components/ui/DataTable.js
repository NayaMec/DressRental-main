import React from 'react';
import { Box, IconButton } from '@chakra-ui/react';
import { FaEllipsisV } from 'react-icons/fa';
import EmptyState from './EmptyState';
import LoadingSkeleton from './LoadingSkeleton';
import {
  Table,
  TableBodyZebra,
  TableData,
  TableHead,
  TableHeader,
  TableRow
} from './Table';

const DataTable = ({ columns, data = [], isLoading, emptyState, onRowClick, rowActions }) => {
  if (isLoading) return <LoadingSkeleton rows={6} />;

  if (!data.length) {
    return (
      <Box bg="surface.card" border="1px solid" borderColor="gray.200" borderRadius="lg">
        <EmptyState {...emptyState} />
      </Box>
    );
  }

  return (
    <Box bg="surface.card" border="1px solid" borderColor="gray.200" borderRadius="lg" overflowX="auto">
      <Table minW="760px">
        <TableHead>
          <TableRow>
            {columns.map(column => (
              <TableHeader key={column.key}>{column.header}</TableHeader>
            ))}
            {rowActions && <TableHeader textAlign="right">Ações</TableHeader>}
          </TableRow>
        </TableHead>
        <TableBodyZebra>
          {data.map(row => (
            <TableRow key={row.id || row.key} onClick={onRowClick ?() => onRowClick(row) : undefined}>
              {columns.map(column => (
                <TableData key={column.key}>{column.render ?column.render(row) : row[column.key]}</TableData>
              ))}
              {rowActions && (
                <TableData textAlign="right">
                  {rowActions(row) || (
                    <IconButton aria-label="Ações" icon={<FaEllipsisV />} size="sm" variant="ghost" />
                  )}
                </TableData>
              )}
            </TableRow>
          ))}
        </TableBodyZebra>
      </Table>
    </Box>
  );
};

export default DataTable;
