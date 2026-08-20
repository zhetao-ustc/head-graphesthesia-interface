#include "PID.h"

PID_P_struct PIDp[NumOfSeg][3];
PID_S_struct PIDs[NumOfSeg][3];

// 初始化PID结构体中的所有参数
// 对第i节，第j个sma丝进行参数初始化
// 默认每根sma丝状态相同，所以所有sma丝的pid参数相同
// PID输入设定与初始化
void PID_Init( float kp_p, float ki_p, float kd_p)
{
	u8 i,j = 0;
	for(i = 0; i < NumOfSeg; i++)
	{
		for(j = 0; j < 3; j++)
		{
			PIDp[i][j].Vhallactual_last = sum[j+3*i]/10;
			PIDp[i][j].Vhallactual = sum[j+3*i]/10;	
			
			PIDp[i][j].Err0 = 0;		
			PIDp[i][j].Err1 = 0;
			PIDp[i][j].Err2 = 0;
			
			PIDp[i][j].Integral = 0;
			PIDp[i][j].Differential = 0;
			PIDp[i][j].PIDp_output = 0;
			
			PIDp[i][j].Kp = -kp_p;
			PIDp[i][j].Ki = -ki_p;
			PIDp[i][j].Kd = -kd_p;
			PIDp[i][j].PIDp_output = 0;
		}
	}
}

void PID_SpeedInit(float kp_s, float ki_s, float kd_s)
{
	u8 i,j = 0;
	for(i = 0; i < seg; i++)
	{
		for(j = 0; j < sma; j++)
		{
			if(PIDp[i][j].Vhallactual > PIDp[i][j].Vhallactual_last)
			{
				PIDs[i][j].speedactual = PIDp[i][j].Vhallactual - PIDp[i][j].Vhallactual_last;			
			}
			else
			{
				PIDs[i][j].speedactual = PIDp[i][j].Vhallactual_last - PIDp[i][j].Vhallactual;				
			}
			
			PIDs[i][j].Err0 = 0;
			PIDs[i][j].Err1 = 0;
			PIDs[i][j].Err2 = 0;
			
			PIDs[i][j].Integral = 0;
			PIDs[i][j].Differential = 0;
			PIDs[i][j].PIDs_output = 0;
			
			PIDs[i][j].Kp = kp_s;
			PIDs[i][j].Ki = ki_s;
			PIDs[i][j].Kd = kd_s;
			PIDs[i][j].PIDs_output = 0;
		}
	}	
}

void PID_RefreshData(void)
{
	u8 i,j = 0;
	
	for(i = 0; i < seg; i++)
	{
		for(j = 0; j < sma; j++)
		{
			PIDp[i][j].Vhallactual_last = PIDp[i][j].Vhallactual;
			PIDp[i][j].Vhallactual = sum[j+3*i]/10;	
			
			if(PIDp[i][j].Vhallactual > PIDp[i][j].Vhallactual_last)
			{
				PIDs[i][j].speedactual = PIDp[i][j].Vhallactual - PIDp[i][j].Vhallactual_last;			
			}
			else
			{
				PIDs[i][j].speedactual = PIDp[i][j].Vhallactual_last - PIDp[i][j].Vhallactual;				
			}
			
			PIDp[i][j].Err2 = PIDp[i][j].Err1;
			PIDp[i][j].Err1 = PIDp[i][j].Err0;
			PIDp[i][j].Err0 = PIDp[i][j].Vhallset - PIDp[i][j].Vhallactual;
			
			PIDs[i][j].Err2 = PIDs[i][j].Err1;
			PIDs[i][j].Err1 = PIDs[i][j].Err0;
			PIDs[i][j].Err0 = PIDs[i][j].speed_set - PIDs[i][j].speedactual;		
		}
	}
	
}
	
void PIDControl(int position_field)
{
	u8 i,j = 0;
	float increment_p,increment_s = 0;
	
	for(i = 0; i < seg; i++)
	{
		for(j = 0; j < sma; j++)
		{
			if(PIDp[i][j].Vhallset != 0 && PIDs[i][j].speed_set != 0)
			{				
				// 判断输出
				if(PIDp[i][j].Err0 >= -position_field)
				{
					// 位置环PID
					increment_p = PIDp[i][j].Kp*(PIDp[i][j].Err0 - PIDp[i][j].Err1) + PIDp[i][j].Ki*PIDp[i][j].Err0 + PIDp[i][j].Kd*(PIDp[i][j].Err1 - PIDp[i][j].Err2);
					if(PIDp[i][j].PIDp_output < 4000)
					{
						PIDp[i][j].PIDp_output = PIDp[i][j].PIDp_output + increment_p;
					}
					else
					{
						PIDp[i][j].PIDp_output = 4000;
					}
					if(PIDp[i][j].PIDp_output < 0)
					{
						PIDp[i][j].PIDp_output = 0;
					}					
					
					setPWM(PCA9685_Addr_1, j+3*i, PIDp[i][j].PIDp_output);
					
				}
				else
				{
					// 速度环PID
					increment_s = PIDs[i][j].Kp*(PIDs[i][j].Err0 - PIDs[i][j].Err1) + PIDs[i][j].Ki*PIDs[i][j].Err0 + PIDs[i][j].Kd*(PIDs[i][j].Err1 - PIDs[i][j].Err2);
					if(PIDs[i][j].PIDs_output < 4000)
					{
						PIDs[i][j].PIDs_output += increment_s;
					}
					else
					{
						PIDs[i][j].PIDs_output = 4000;
					}				
					if(PIDs[i][j].PIDs_output < 0)
					{
						PIDs[i][j].PIDs_output = 0;
					}					
					
					setPWM(PCA9685_Addr_1, j+3*i, PIDs[i][j].PIDs_output);
				}
			}

		}
	}
}


