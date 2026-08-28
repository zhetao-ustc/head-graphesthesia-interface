
#ifndef __S2_H
#define __S2_H

#include  "stdio.h"
#include  "usart.h"
#include  "string.h"
#include   "spi.h"
#include  <math.h>
static uint8_t crc8_cal(const uint8_t *puchMsg, uint32_t usDataLen);
static uint8_t *module_ex_read1(uint8_t func_code, uint16_t addr, uint16_t len);
static void module_ex_write1(uint8_t func_code, uint16_t addr, uint16_t len, int8_t *pdata);
void module_ex_test(void);
static void module_ex_write2(uint8_t func_code, uint16_t addr, uint16_t len, int8_t *pdata);
static void module_ex_write3(uint8_t func_code, uint16_t addr, uint16_t len, int8_t *pdata);
static void module_ex_write4(uint8_t func_code, uint16_t addr, uint16_t len, int8_t *pdata);
static uint8_t *module_ex_read2(uint8_t func_code, uint16_t addr, uint16_t len);
static uint8_t *module_ex_read3(uint8_t func_code, uint16_t addr, uint16_t len);
static uint8_t *module_ex_read4(uint8_t func_code, uint16_t addr, uint16_t len);





#endif
