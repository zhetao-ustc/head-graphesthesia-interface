#include "Motor.h"
#include "stdio.h"
#include "adc.h"
#include "usart.h"
#include "Sensor.h"
//motor1&2：MCP内收外展+伸直；motor3：PIP伸直；motor4：总弯曲*	
Motor_Struct motor[Motor_Num];
PID_Increment_Struct PID_Speed[Motor_Num];//电机出轴转速PID参数
PID_Increment_Struct PID_Position[Motor_Num];//电机出轴转速PID参数
PID_Increment_Struct PID_Angle[Motor_Num];//电机出轴转过的角度PID参数

//电机：实测给到目标值359.2°，实际转过约为1圈，所以认为一圈是359.2°

//*HALL_AD值的全局变量
uint16_t ADC_HallValue[Hall_Num] = {0};
//4个电机全是3000RPM的maxon10mm电机，对应的PID参数
float Kp_Position[Hall_Num]={5, 1.5, 1.5, 1.5};
float Ki_Position[Hall_Num]={0, 0, 0, 0};
float Kd_Position[Hall_Num]={0, 0, 0, 0};
float Kp_Angle[Motor_Num]={1, 1, 1, 1};
float Ki_Angle[Motor_Num]={0, 0, 0, 0};
float Kd_Angle[Motor_Num]={0, 0, 0, 0};
float Kp_Speed[Motor_Num]={0.7, 0.8, 0.8, 0.8};
float Ki_Speed[Motor_Num]={0.1, 0.1, 0.1, 0.1};
float Kd_Speed[Motor_Num]={0.1, 0, 0, 0};//printf放进主循环时的PID参数，与单个电机相同，响应迅速


float actual_position = 0.0f; // 实际位置（米）
float actual_velocity = 0.0f; // 实际速度（米/秒）
float desired_finger_angle = -0.0f; // 全局目标角度
float raw_force_1 ,raw_force_2 ,raw_force_3;
float high_freq_force;
int8_t change_position_flag = 0;
int8_t cont;
int8_t change = 0;

typedef struct {
    uint16_t steady_counter;    // 稳态计数器
    float force_buffer[10];     // 力采样窗口
    uint8_t force_index;        // 力采样索引
    float last_force;           // 上一周期力值
    uint8_t drag_enabled;       // 拖动使能标志
} DragDetector;

DragDetector drag_det = {
    .steady_counter = 0,
    .drag_enabled = 1
};



	
//*打开各个定时器，并且开启各项功能和参数初始化*
void Motor_Init(void)
{
	//*开启PWM定时器 + Encoder定时器 + 10ms中断定时器
    HAL_TIM_PWM_Start(&htim1, TIM_CHANNEL_1);
	HAL_TIM_PWM_Start(&htim1, TIM_CHANNEL_2);
	HAL_TIM_PWM_Start(&htim1, TIM_CHANNEL_3);
	HAL_TIM_PWM_Start(&htim1, TIM_CHANNEL_4);//开启TIM1的PWM输出
	
	HAL_TIM_PWM_Start(&htim5, TIM_CHANNEL_1);
	HAL_TIM_PWM_Start(&htim5, TIM_CHANNEL_2);
	HAL_TIM_PWM_Start(&htim5, TIM_CHANNEL_3);
	HAL_TIM_PWM_Start(&htim5, TIM_CHANNEL_4);//开启TIM5的PWM输出	
	
	HAL_TIM_Encoder_Start(&htim2, TIM_CHANNEL_ALL);//开启TIM2的Encoder
  HAL_TIM_Base_Start_IT(&htim2);//开启Encoder更新中断,防溢出处理	
	HAL_TIM_Encoder_Start(&htim3, TIM_CHANNEL_ALL);//开启TIM8的Encoder
  HAL_TIM_Base_Start_IT(&htim3);//开启Encoder更新中断,防溢出处理	
	HAL_TIM_Encoder_Start(&htim4, TIM_CHANNEL_ALL);//开启TIM4的Encoder
  HAL_TIM_Base_Start_IT(&htim4);//开启Encoder更新中断,防溢出处理	
	HAL_TIM_Encoder_Start(&htim8, TIM_CHANNEL_ALL);//开启TIM8的Encoder
  HAL_TIM_Base_Start_IT(&htim8);//开启Encoder更新中断,防溢出处理	
	
	HAL_TIM_Base_Start_IT(&htim6);//开启TIM6的10ms中断
	change_position_flag = 0;
	uint8_t i=0;
	for(i=0;i<Motor_Num;i++)
	{
		//*清零电机当前角度&速度*
		motor[i].CurrentAngle = 0;
		motor[i].CurrentSpeed = 0;
		//*设置电机角度式PID值*
		PID_Angle[i].Kp = Kp_Angle[i];
		PID_Angle[i].Ki = Ki_Angle[i];
		PID_Angle[i].Kd = Kd_Angle[i];
		PID_Angle[i].Error_Last1 = 0;
		PID_Angle[i].Error_Last2 = 0;
		PID_Angle[i].Out_Last = 0;
		//*设置电机速度式PID值*	
		PID_Speed[i].Kp = Kp_Speed[i];
		PID_Speed[i].Ki = Ki_Speed[i];
		PID_Speed[i].Kd = Kd_Speed[i];
		PID_Speed[i].Error_Last1 = 0;
		PID_Speed[i].Error_Last2 = 0;
		PID_Speed[i].Out_Last = 0;	
	}
	for(i=0;i<Hall_Num;i++)
	{
		//*设置手指关节位置PID值*
		PID_Position[i].Kp = Kp_Position[i];
		PID_Position[i].Ki = Ki_Position[i];
		PID_Position[i].Kd = Kd_Position[i];
		PID_Position[i].Error_Last1 = 0;
		PID_Position[i].Error_Last2 = 0;
		PID_Position[i].Out_Last = 0;
	}
}

//*主要的10ms定时中断处理函数*
void HAL_TIM_PeriodElapsedCallback(TIM_HandleTypeDef *htim)
{
	int16_t set_speed[Motor_Num] = {0};
	float filtered_force;
	if(htim->Instance == htim6.Instance)//【1】进入10ms中断
	{
		
	    //*对Motor.Num个电机做PID计算*		
		float *force_1 , *force_2 ,*force_3;

		uint8_t i;
		int16_t x;
		
//指尖力采集**************************************************************************
		if(Serial_RxPacket[2]==0)//辨识位[2]为0时使用实际力
		{
			force_1 = get_force_3(1); // 原始数据读取
			force_2 = get_force_3(2); // 原始数据读取
			force_3 = get_force_3(3); // 原始数据读取
			raw_force_1 = force_1[3];
			raw_force_2 = force_2[3];
			raw_force_3 = force_3[3];
			filtered_force = Smooth_Force_Filter(raw_force_1) * FORCE_SCALE;
			//high_freq_force = Bandpass_Process(raw_force);
		}
		
		if(Serial_RxPacket[2]==1)//辨识位[2]为1时使用模拟力,辨识位【3】为模式选择
			{
			mode_selection(Serial_RxPacket[3]);
				
//			get_force();                  //本来无需使用该函数，但是不使用的话hal_GetTick()的值会卡住，导致OS检测失效，原因初步推断为传感器采集过程中的delay函数修改了systick的相关配置。
				
			raw_force_1 = Simulate_Force(); // 获取模拟力（单位0.1N）
      filtered_force = raw_force_1 * FORCE_SCALE;
			
			}

			motor[0].force = filtered_force;
			float f = raw_force_1 * FORCE_SCALE;
//***************************************************************************************		
			
		for(i=0;i<1;i++){
			motor[i].IOFlag  = Serial_RxPacket[9];//*串口接收标志位[9]，0关、1开*
			motor[i].CurrentAngle += Get_Angle(i);//*采集电机1234当前出轴角度*
			motor[i].CurrentSpeed = Get_Speed(i);//*采集电机1234当前出轴转速*
			motor[i].CurrentPosition = ADC_HallValue[i];//*采集关节1234当前霍尔值*

			
			//保护程序，设置一个最大圈数。超过了就回零点			
			if(motor[0].CurrentAngle <= Max_Angle  && motor[0].CurrentAngle >= -Max_Angle){}
			else{Serial_RxPacket[HEXNum-2]=1;Serial_RxPacket[1] = 30;Serial_RxPacket[0] = 0;}
			
//**********************************************************************************************************************************************************************************
			if(Serial_RxPacket[8]==1){//*【2-1】辨识位[8]为1时，出轴角度PID*
			    motor[i].TargetAngle = 359.2 * Serial_RxPacket[2*i];//*1234电机：接收目标出轴角度，高8位，代表圈数********
			    motor[i].TargetSpeed = PID_Increment(&PID_Angle[i], motor[i].CurrentAngle, motor[i].TargetAngle);//角度式PID
				if(motor[i].TargetSpeed > 23 * Serial_RxPacket[2*i+1])motor[i].TargetSpeed = 23 * Serial_RxPacket[2*i+1];
				else if(motor[i].TargetSpeed < -23 * Serial_RxPacket[2*i+1])motor[i].TargetSpeed = -23 * Serial_RxPacket[2*i+1];//设定速度阈值，低8位，范围0~100
				if(PID_Angle[i].Error_Last1 >= -10 && PID_Angle[i].Error_Last1 <= 10)motor[i].TargetSpeed = 0;//+-20差距内直接停止电机
			}
//**********************************************************************************************************************************************************************************
			else if(Serial_RxPacket[8]==2){//*【2-2】辨识位[8]为2时，关节位置PID*
				motor[i].TargetPosition = (Serial_RxPacket[2*i]<<8)|(Serial_RxPacket[2*i+1]);//*1234关节：接收且合并目标关节霍尔值的高8位+低8位*
				motor[i].TargetSpeed = PID_Increment(&PID_Position[i], motor[i].CurrentPosition, motor[i].TargetPosition);//位置式PID
				if(PID_Position[i].Error_Last1 >= 25)motor[i].TargetSpeed = 2750;
				else if(PID_Position[i].Error_Last1 <= -25)motor[i].TargetSpeed = -2750;//目标与实际关节霍尔值，相差超过25 固定以速度MAX2300运行
				if(PID_Position[i].Error_Last1 <= 5&&PID_Position[i].Error_Last1 >= -5)motor[i].TargetSpeed = 0;
				if(motor[i].CurrentAngle <-5000)motor[i].TargetSpeed = 0;
				if(i == 1)motor[i].TargetSpeed = -motor[i].TargetSpeed;
			}
//**********************************************************************************************************************************************************************************
			else if(Serial_RxPacket[8]==3){//*【2-3】辨识位[8]为3时，反转的出轴角度PID*
				motor[0].TargetAngle = -359.2 * Serial_RxPacket[2*0];//*1234电机：接收目标出轴角度，高8位，代表圈数*
			    motor[0].TargetSpeed = PID_Increment(&PID_Angle[0], motor[0].CurrentAngle, motor[0].TargetAngle);//角度式PID
				if(motor[0].TargetSpeed > 23 * Serial_RxPacket[2*0+1])motor[0].TargetSpeed = 23 * Serial_RxPacket[2*0+1];
				else if(motor[i].TargetSpeed < -23 * Serial_RxPacket[2*0+1])motor[0].TargetSpeed = -23 * Serial_RxPacket[2*0+1];//设定速度阈值，低8位，范围0~100
//				if(PID_Angle[i].Error_Last1 >= -10 && PID_Angle[i].Error_Last1 <= 10)motor[i].TargetSpeed = 0;//+-20差距内直接停止电机
//			    if(PID_Angle[i].Error_Last1 >= 4*275)motor[i].TargetSpeed = 30 * Serial_RxPacket[2*i+1];
//			    else if(PID_Angle[i].Error_Last1 <= -4*275)motor[i].TargetSpeed = -30 * Serial_RxPacket[2*i+1];//设定速度阈值，低8位，范围0~100
			}
//**********************************************************************************************************************************************************************************
			else if(Serial_RxPacket[HEXNum-2]==4){//*【2-4】辨识位[HEXNum-2]为4时,编码器圈数清零*
			    motor[0].CurrentAngle = 0;motor[0].TargetAngle = 0;
				motor[0].CurrentSpeed = 0;motor[0].TargetSpeed = 0;Serial_RxPacket[0] = 0;Serial_RxPacket[1] = 0;//全部清零，并且急停下来
			}	
//******************************************************************************************************************************************************************************			
			else if(Serial_RxPacket[HEXNum-2]==5){//*【2-5】辨识位[HEXNum-2]为5时*速度控制+力反馈Kp控制
				if(Serial_RxPacket[1] != 0)motor[0].TargetSpeed = Serial_RxPacket[0] * 23;
				if(Serial_RxPacket[1] == 0)//第二位是一个回零指令
				{
		  motor[0].TargetAngle = 0;
			motor[0].TargetSpeed = PID_Increment(&PID_Angle[0], motor[0].CurrentAngle, motor[0].TargetAngle);//角度式PID
			if(motor[0].TargetSpeed > 23 * 100)motor[0].TargetSpeed = 23 * 100;
			else if(motor[0].TargetSpeed < -23 * 100)motor[0].TargetSpeed = -23 * 100;//设定速度阈值，低8位，范围0~100
			}

//				if(Serial_RxPacket[2] == 1){         //第三位为1时增加目标力           //该模块的作用时改变目标力，与改变虚拟力模式的功能相冲突，现弃用
//				change = change + Serial_RxPacket[3];//第四位控制输出力的大小，
//					Serial_RxPacket[2] = 0;
//					Serial_RxPacket[3] = 0;
//					}
//				else if(Serial_RxPacket[2] == 2){    //第三位为2时减小目标力
//         change =change - Serial_RxPacket[3];
//				 Serial_RxPacket[2] = 0;
//				 Serial_RxPacket[3] = 0;
//				}
//				
//				motor[0].target_force = TARGET_FORCE  + change;
					motor[0].target_force = 15;
				if(f>=1&&f<=MAX_FORCE + change)
				{
				x = Serial_RxPacket[2*i] * 23 - (Serial_RxPacket[2*i] * 23)*f/(TARGET_FORCE);
				motor[i].TargetSpeed = x;
        }	
				else if((f >= MAX_FORCE + change&&f <= 255) ||  f == 300)//大于最大值或者传感器读数错误就以最大速度回到零点
			  {
		  	motor[i].TargetAngle = 0;
			  motor[i].TargetSpeed = PID_Increment(&PID_Angle[i], motor[i].CurrentAngle, motor[i].TargetAngle);//角度式PID
		   	if(motor[i].TargetSpeed > 23 * 100)motor[i].TargetSpeed = 23 * 100;
			  else if(motor[i].TargetSpeed < -23 * 100)motor[i].TargetSpeed = -23 * 100;//设定速度阈值，低8位，范围0~100
			  }
			}
//**************************************************************************************************************************************************
			else if(Serial_RxPacket[HEXNum-2]==6){//*【2-6】辨识位[HEXNum-2]为6时*导纳控制
      /* 单位转换 */
      // 电机角度->手指角度->线位移
      float finger_angle = motor[0].CurrentAngle / GEAR_RATIO;  // 传动比转换
      actual_position = finger_angle * (3.1415926f/FULL_CIRCLE) * FINGER_RADIUS;
    
      // 电机转速->手指线速度
      float finger_speed_deg = (motor[0].CurrentSpeed * RPM_TO_DEG_S) / GEAR_RATIO;
      actual_velocity = finger_speed_deg * (3.1415926f/FULL_CIRCLE) * FINGER_RADIUS;
				
	  	//设置目标位置（混合控制：实际力 + 目标位置吸引力）
				if(change_position_flag == 0){
  		desired_finger_angle = -Serial_RxPacket[0];}
  		float position_error = desired_finger_angle*(3.1415926f/180.0f)*FINGER_RADIUS - actual_position;
      float composite_force = motor[0].force + STIFFNESS*position_error - DAMPING*actual_velocity;
				
				
			/* 导纳控制计算 */
			float accel = composite_force / MASS;
				
			/* 欧拉积分 */
			actual_velocity += accel * DT;
			actual_position += actual_velocity * DT;
		
			/* 逆转换：期望位置->电机目标角度 */
			float target_finger_angle = (actual_position / FINGER_RADIUS) * (FULL_CIRCLE/3.1415926f);
			motor[0].TargetAngle = target_finger_angle * GEAR_RATIO;
			
//			 /* 新增：拖动悬停检测 */
//			if(drag_det.drag_enabled) {
//        // 更新力采样窗口
//        drag_det.force_buffer[drag_det.force_index] = filtered_force;
//        drag_det.force_index = (drag_det.force_index + 1) % 10;
//        
//        // 计算力变化量（最大值-最小值）
//        float min_f = drag_det.force_buffer[0];
//        float max_f = drag_det.force_buffer[0];
//        for(int i=1; i<10; i++) {
//            if(drag_det.force_buffer[i] < min_f) min_f = drag_det.force_buffer[i];
//            if(drag_det.force_buffer[i] > max_f) max_f = drag_det.force_buffer[i];
//        }
//        float force_variance = max_f - min_f;
//        
//        
//        // 稳态条件判断
//        if(force_variance < FORCE_VARIANCE_THRES && 
//           fabs(motor[0].CurrentSpeed) < SPEED_STEADY_THRES) 
//        {
//            if(++drag_det.steady_counter >= DRAG_STEADY_TIME) {
//                // 更新期望位置到当前位置
//                desired_finger_angle = finger_angle; 
//                drag_det.steady_counter = 0;
//                printf("New position locked: %.1f°\n", finger_angle);
//								change_position_flag = 1;
//							
//            }
//        } else {
//            drag_det.steady_counter = 0; // 重置计数器
//        }
//    }
//    
		
			/* PID计算 */
			motor[0].TargetSpeed = PID_Increment(&PID_Angle[0], motor[0].CurrentAngle, motor[0].TargetAngle);//角度式PID
			if(motor[i].TargetSpeed > 23 * 100)motor[i].TargetSpeed = 23 * 100;
			else if(motor[i].TargetSpeed < -23 * 100)motor[i].TargetSpeed = -23 * 100;//设定速度阈值，低8位，范围0~2300rpm
			}
//**************************************************************************************************************************************************
			//*分割：上面是角度/位置环PID，下面是速度环PID
			set_speed[0] = PID_Increment(&PID_Speed[0], motor[0].CurrentSpeed, motor[0].TargetSpeed);//速度式PID
			if(set_speed[0] >= 1000)set_speed[0] = 1000;
			else if(set_speed[0] <= -1000)set_speed[0] = -1000;//满占空比对应的CCR值为1000，起到限幅作用
			if(set_speed[i] >= -5 && set_speed[i] <= 5)set_speed[i] = 0;//占空比在5%以内认为已到位置

//			OSC_Update(motor[0].CurrentSpeed);
			Set_Motor(i, set_speed[0], motor[0].IOFlag);//*电机1做出响应*	0
			
			if(cont == 1-1){  //延迟函数（为了不占用资源获得精确的延迟），延迟时间为 (x * 10)ms
	  printf("FF %.1f %.1f %.1f 0.0 FE\n",raw_force_1,raw_force_2 ,raw_force_3);
				//all_get_force_z();

			cont = 0;}
			else{cont ++;}
		}
	}
}		

//*电机做出响应*
void Set_Motor(uint8_t i, int16_t set_speed, uint8_t flag)
{
	if(flag == 0)set_speed = 0;
	switch(i)
	{
		case 0:__HAL_TIM_SetCompare(&htim1, TIM_CHANNEL_1, 500 + set_speed/2);__HAL_TIM_SetCompare(&htim1, TIM_CHANNEL_2, 500 - set_speed/2);break;
		case 1:__HAL_TIM_SetCompare(&htim1, TIM_CHANNEL_3, 500 + set_speed/2);__HAL_TIM_SetCompare(&htim1, TIM_CHANNEL_4, 500 - set_speed/2);break;
		case 2:__HAL_TIM_SetCompare(&htim5, TIM_CHANNEL_1, 500 + set_speed/2);__HAL_TIM_SetCompare(&htim5, TIM_CHANNEL_2, 500 - set_speed/2);break;
		case 3:__HAL_TIM_SetCompare(&htim5, TIM_CHANNEL_3, 500 + set_speed/2);__HAL_TIM_SetCompare(&htim5, TIM_CHANNEL_4, 500 - set_speed/2);break;
		default:break;
	}
}

//*分别获取4输出轴转速：电机1 & 2 & 3 & 4*
float Get_Speed(uint8_t i)
{
    int16_t zj = 0 ;
	float CurrentSpeed = 0;
	switch(i)
	{
		//为计算转速做转换，单位是RPM（采样周期10ms、电机1/2/3/4减速比3.75:1(15:4)，编码器线数1024、设定是一个周期测4次）
		case 0:zj = __HAL_TIM_GetCounter(&htim2);__HAL_TIM_SetCounter(&htim2, 0); CurrentSpeed = (float)(zj * 100 * 60) / (4 * 16 * 4) ;break;
		case 1:zj = __HAL_TIM_GetCounter(&htim3);__HAL_TIM_SetCounter(&htim3, 0); CurrentSpeed = (float)(zj * 100 * 60) / (4 * 16 * 4) ;break;
		case 2:zj = __HAL_TIM_GetCounter(&htim4);__HAL_TIM_SetCounter(&htim4, 0); CurrentSpeed = (float)(zj * 100 * 60) / (4 * 16 * 4) ;break;
		case 3:zj = __HAL_TIM_GetCounter(&htim8);__HAL_TIM_SetCounter(&htim8, 0); CurrentSpeed = (float)(zj * 100 * 60) / (4 * 16 * 4) ;break;
		default:break;
	}	
    return CurrentSpeed;	
}

//*分别获取4输出轴转过的角度：电机1 & 2 & 3 & 4*
float Get_Angle(uint8_t i)
{
	int16_t zj = 0 ;
	float CurrentAngle = 0;
	switch(i)
	{
		//为计算角度做转换，单位是°（一圈360°、电机1/2/3/4减速比3.75:1(15:4)，编码器线数1024、设定是一个周期测4次）
		case 0:zj = __HAL_TIM_GetCounter(&htim2);CurrentAngle = (float)(zj * 360)/ (4 * 16 * 4) ;break;
		case 1:zj = __HAL_TIM_GetCounter(&htim3);CurrentAngle = (float)(zj * 360)/ (4 * 16 * 4) ;break;
		case 2:zj = __HAL_TIM_GetCounter(&htim4);CurrentAngle = (float)(zj * 360)/ (4 * 16 * 4) ;break;
		case 3:zj = __HAL_TIM_GetCounter(&htim8);CurrentAngle = (float)(zj * 360)/ (4 * 16 * 4) ;break;
		default:break;
	}
	
    return CurrentAngle;
}

//*电机1-根据位置传感AD1&AD2差值，计算目标圈数*
int16_t Cal_Angle_1(uint16_t AD1 , uint16_t AD2)
{
	int16_t Angle=0 , Angle1=0 , Angle2=0;	
	if(AD1>2050&&AD1<=2200)Angle1 = -268*((AD1-2330)*2/105);
	else if(AD1>2630&&AD1<=3250)Angle1 = -268*((AD1-2330)*1/210);
	else Angle1 = 0;	
//	if(AD2>2050&&AD2<=2332)Angle2 = 268*((AD2-2332)*9/197+9);
//	else if(AD2>2332&&AD2<=3116)Angle2 = 268*((AD2-3116)*6/784+15);
//	else if(AD2>3116&&AD2<=3250)Angle2 = 268*((AD2-3150)*1/17+17);
	if(AD2>=2100&&AD2<=3180)Angle2 = 268*((AD2-2156)*15/984);		
	else Angle2 = 0;
	Angle = Angle1 + Angle2;
	return Angle;
}
//*电机2-根据位置传感AD1&AD2差值，计算目标圈数*
int16_t Cal_Angle_2(uint16_t AD1 , uint16_t AD2)
{
	int16_t Angle=0 , Angle1=0 , Angle2=0;
	if(AD1>2050&&AD1<=2200)Angle1 = 268*((AD1-2330)*2/105);
	else if(AD1>2630&&AD1<=3250)Angle1 = 268*((AD1-2330)*1/210);
	else Angle1 = 0;
//	if(AD2>2050&&AD2<=2332)Angle2 = 268*((AD2-2332)*9/197+9);
//	else if(AD2>2332&&AD2<=3116)Angle2 = 268*((AD2-3116)*6/784+15);
//	else if(AD2>3116&&AD2<=3250)Angle2 = 268*((AD2-3150)*1/17+17);
	if(AD2>=2100&&AD2<=3180)Angle2 = 268*((AD2-2156)*15/984);	
	else Angle2 = 0;
	Angle = Angle1 + Angle2;
	return Angle;
}

//*电机3-根据位置传感AD差值，计算目标圈数*
int16_t Cal_Angle_3(uint16_t AD)
{
	int16_t Angle=0;	
//	if(AD>2150&&AD<=2320)Angle = 268*((AD-2210)*7/110);
//	else if(AD>2320&&AD<=3151)Angle = 268*((AD-3151)*6/831+13);
//	else if(AD>3151&&AD<=3250)Angle = 268*((AD-3195)*2/37+15);
	if(AD>=2170&&AD<=3220)Angle = 268*((AD-2210)*12/970);
	else Angle = 0;
	return Angle;
}

//*增量式PID计算*
float PID_Increment(PID_Increment_Struct *PID, float Current, float Target)
{
    float err,//误差
          out,//输出
          proportion,//比例
          differential;//微分
    err = (float)Target - (float)Current;//计算误差
    proportion = (float)err - (float)PID->Error_Last1;//计算比例项
    differential = (float)err - 2 * (float)PID->Error_Last1 + (float)PID->Error_Last2;//计算微分项
    out = (float)PID->Out_Last + (float)PID->Kp * proportion + (float)PID->Ki * err + (float)PID->Kd * differential;//计算PID本次输出
    
	PID->Error_Last2 = PID->Error_Last1;//更新上上次误差
    PID->Error_Last1 = err;//更新上次误差
    PID->Out_Last = out;//更新上次输出
    return out;
}

void Enable_Drag_Lock(uint8_t enable)
{
    drag_det.drag_enabled = enable;
    if(!enable) {
        drag_det.steady_counter = 0;
        memset(drag_det.force_buffer, 0, sizeof(drag_det.force_buffer));
    }
}
/*大致步骤：

1. 读取传感器数据，转换单位。

2. 使用导纳模型计算期望的位置调整。

3. 通过欧拉积分更新目标位置。

4. 使用PID控制电机到目标位置。

5. 设置电机输出。*/
